// ============================================================================
// Database 2 (MariaDB 10.11) Validation Worker Node in C# (.NET 8)
// Operating System: Debian 12 Bookworm (Heterogeneous Node 3)
// Validates client authentication tokens, quotas, and pathology model status.
// Uses SemaphoreSlim for race-condition-free concurrent MariaDB transactions.
// ============================================================================

using System;
using System.Text;
using System.Text.Json;
using System.Threading;
using System.Threading.Tasks;
using RabbitMQ.Client;
using RabbitMQ.Client.Events;
using MySqlConnector;

namespace PC3.WorkerValidation
{
    public class ValidationRequest
    {
        public string? request_id { get; set; }
        public string? client_id { get; set; }
        public string? token_auth { get; set; }
        public string? model_id { get; set; }
    }

    public class ValidationResponse
    {
        public string? request_id { get; set; }
        public bool is_valid { get; set; }
        public string? client_id { get; set; }
        public string? model_id { get; set; }
        public string? reason { get; set; }
        public string worker_node_id { get; set; } = "NODO_DEBIAN_CSHARP_01";
    }

    class Program
    {
        private static readonly string RabbitHost = Environment.GetEnvironmentVariable("RABBITMQ_HOST") ?? "localhost";
        private static readonly int RabbitPort = int.TryParse(Environment.GetEnvironmentVariable("RABBITMQ_PORT"), out var p) ? p : 5672;
        
        private static readonly string MariaHost = Environment.GetEnvironmentVariable("MARIADB_HOST") ?? "localhost";
        private static readonly int MariaPort = int.TryParse(Environment.GetEnvironmentVariable("MARIADB_PORT"), out var mp) ? mp : 3306;
        private static readonly string MariaDb = Environment.GetEnvironmentVariable("MARIADB_DB") ?? "bd2_validation";
        private static readonly string MariaUser = Environment.GetEnvironmentVariable("MARIADB_USER") ?? "admin_maria";
        private static readonly string MariaPass = Environment.GetEnvironmentVariable("MARIADB_PASS") ?? "changeme_mariadb";

        private static string ConnectionString => 
            $"Server={MariaHost};Port={MariaPort};Database={MariaDb};User ID={MariaUser};Password={MariaPass};Pooling=true;MinimumPoolSize=5;MaximumPoolSize=30;";

        private static readonly SemaphoreSlim DbThrottler = new SemaphoreSlim(12, 12);
        private const string QueueValidation = "cola_validacion_cliente";

        static void Main(string[] args)
        {
            Console.WriteLine("============================================================================");
            Console.WriteLine("[Node 3 - Debian 12] C# .NET 8 Validation Worker for Database 2 (MariaDB)");
            Console.WriteLine($"RabbitMQ: {RabbitHost}:{RabbitPort} | MariaDB: {MariaHost}:{MariaPort}/{MariaDb}");
            Console.WriteLine("============================================================================");

            var factory = new ConnectionFactory() { HostName = RabbitHost, Port = RabbitPort, DispatchConsumersAsync = true };
            IConnection? connection = null;

            int retries = 0;
            while (connection == null && retries < 15)
            {
                try
                {
                    connection = factory.CreateConnection();
                    Console.WriteLine("[+] Connected to RabbitMQ successfully from C# worker.");
                }
                catch (Exception ex)
                {
                    retries++;
                    Console.WriteLine($"[-] Connection attempt {retries}/15 failed: {ex.Message}. Retrying in 2s...");
                    Thread.Sleep(2000);
                }
            }

            if (connection == null)
            {
                Console.WriteLine("[!] Fatal: Could not establish connection to RabbitMQ. Terminating.");
                return;
            }

            using var channel = connection.CreateModel();
            channel.QueueDeclare(queue: QueueValidation, durable: true, exclusive: false, autoDelete: false, arguments: null);
            channel.BasicQos(0, 10, false);

            var consumer = new AsyncEventingBasicConsumer(channel);
            consumer.Received += async (model, ea) =>
            {
                var body = ea.Body.ToArray();
                var jsonStr = Encoding.UTF8.GetString(body);
                var replyProps = channel.CreateBasicProperties();
                replyProps.CorrelationId = ea.BasicProperties.CorrelationId;

                ValidationResponse response;
                try
                {
                    var req = JsonSerializer.Deserialize<ValidationRequest>(jsonStr);
                    response = await ValidateTransactionAsync(req);
                }
                catch (Exception ex)
                {
                    response = new ValidationResponse
                    {
                        is_valid = false,
                        reason = $"Internal validation failure: {ex.Message}"
                    };
                }

                if (!string.IsNullOrEmpty(ea.BasicProperties.ReplyTo))
                {
                    var resBytes = Encoding.UTF8.GetBytes(JsonSerializer.Serialize(response));
                    channel.BasicPublish(
                        exchange: "",
                        routingKey: ea.BasicProperties.ReplyTo,
                        basicProperties: replyProps,
                        body: resBytes);
                }

                channel.BasicAck(deliveryTag: ea.DeliveryTag, multiple: false);
            };

            channel.BasicConsume(queue: QueueValidation, autoAck: false, consumer: consumer);
            Console.WriteLine($"[+] Listening for validation requests on '{QueueValidation}'...");

            // Keep process running
            var autoEvent = new AutoResetEvent(false);
            autoEvent.WaitOne();
        }

        private static async Task<ValidationResponse> ValidateTransactionAsync(ValidationRequest? req)
        {
            if (req == null || string.IsNullOrEmpty(req.client_id))
            {
                return new ValidationResponse { is_valid = false, reason = "Null or empty client payload" };
            }

            await DbThrottler.WaitAsync();
            try
            {
                using var conn = new MySqlConnection(ConnectionString);
                await conn.OpenAsync();

                // 1. Validate Client Authorization and Active State
                using var cmdClient = new MySqlCommand(
                    "SELECT auth_token, is_active FROM authorized_clients WHERE client_id = @cid LIMIT 1;", conn);
                cmdClient.Parameters.AddWithValue("@cid", req.client_id);

                using var reader = await cmdClient.ExecuteReaderAsync();
                if (!await reader.ReadAsync())
                {
                    await reader.CloseAsync();
                    await AuditAsync(conn, req, false, "Unknown Client ID");
                    return new ValidationResponse { request_id = req.request_id, is_valid = false, reason = "Client ID not registered in Database 2" };
                }

                var registeredToken = reader.GetString("auth_token");
                var isActive = reader.GetBoolean("is_active");
                await reader.CloseAsync();

                if (!isActive)
                {
                    await AuditAsync(conn, req, false, "Client account deactivated");
                    return new ValidationResponse { request_id = req.request_id, is_valid = false, reason = "Client access is suspended" };
                }

                if (!string.Equals(registeredToken, req.token_auth, StringComparison.Ordinal))
                {
                    await AuditAsync(conn, req, false, "Invalid Authentication Token");
                    return new ValidationResponse { request_id = req.request_id, is_valid = false, reason = "Cryptographic token mismatch" };
                }

                // 2. Validate Pathology Model Status
                if (!string.IsNullOrEmpty(req.model_id))
                {
                    using var cmdModel = new MySqlCommand(
                        "SELECT is_active FROM pathology_models WHERE model_id = @mid LIMIT 1;", conn);
                    cmdModel.Parameters.AddWithValue("@mid", req.model_id);

                    using var modelReader = await cmdModel.ExecuteReaderAsync();
                    if (!await modelReader.ReadAsync())
                    {
                        await modelReader.CloseAsync();
                        await AuditAsync(conn, req, false, "Unknown Pathology Model");
                        return new ValidationResponse { request_id = req.request_id, is_valid = false, reason = "Requested model ID is not cataloged" };
                    }
                    var modelActive = modelReader.GetBoolean("is_active");
                    await modelReader.CloseAsync();

                    if (!modelActive)
                    {
                        await AuditAsync(conn, req, false, "Pathology Model Inactive");
                        return new ValidationResponse { request_id = req.request_id, is_valid = false, reason = "Model is currently offline" };
                    }
                }

                // 3. Record Successful Audit
                await AuditAsync(conn, req, true, "APPROVED");

                return new ValidationResponse
                {
                    request_id = req.request_id,
                    is_valid = true,
                    client_id = req.client_id,
                    model_id = req.model_id,
                    reason = "Authorized and active"
                };
            }
            finally
            {
                DbThrottler.Release();
            }
        }

        private static async Task AuditAsync(MySqlConnection conn, ValidationRequest req, bool approved, string reason)
        {
            try
            {
                using var cmdAudit = new MySqlCommand(
                    @"INSERT INTO validation_audits (request_id, client_id, model_id, validation_status, rejection_reason, evaluated_at)
                      VALUES (@rid, @cid, @mid, @status, @reason, NOW());", conn);
                cmdAudit.Parameters.AddWithValue("@rid", req.request_id ?? "UNKNOWN");
                cmdAudit.Parameters.AddWithValue("@cid", req.client_id ?? "UNKNOWN");
                cmdAudit.Parameters.AddWithValue("@mid", req.model_id ?? "UNKNOWN");
                cmdAudit.Parameters.AddWithValue("@status", approved ? "APPROVED" : "REJECTED");
                cmdAudit.Parameters.AddWithValue("@reason", reason);
                await cmdAudit.ExecuteNonQueryAsync();
            }
            catch (Exception ex)
            {
                Console.WriteLine($"[!] Audit write warning: {ex.Message}");
            }
        }
    }
}
