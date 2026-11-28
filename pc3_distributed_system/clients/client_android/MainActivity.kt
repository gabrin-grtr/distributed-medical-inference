package com.example.myapplicationcli05_01

import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.Color
import android.os.Bundle
import android.util.Base64
import android.view.View
import android.widget.*
import androidx.appcompat.app.AppCompatActivity
import kotlinx.coroutines.*
import org.json.JSONArray
import org.json.JSONObject
import java.io.BufferedReader
import java.io.InputStreamReader
import java.io.OutputStreamWriter
import java.net.HttpURLConnection
import java.net.InetSocketAddress
import java.net.Socket
import java.net.URL
import java.nio.charset.StandardCharsets
import java.util.UUID
import kotlin.math.exp
import kotlin.math.hypot
import kotlin.math.sin

class MainActivity : AppCompatActivity() {

    data class TestCase(
        val caseId: String,
        val modelId: String,
        val caseTitle: String,
        val sampleType: String,
        val groundTruth: String,
        val modality: String,
        val citation: String,
        val imageB64: String? = null
    )

    private lateinit var etHost: EditText
    private lateinit var etPort: EditText
    private lateinit var etTopic: EditText
    private lateinit var btnPresetCloud: Button
    private lateinit var btnPresetLocalTcp: Button
    private lateinit var tvSessionId: TextView
    private lateinit var spinnerPathology: Spinner
    private lateinit var spinnerTestCase: Spinner
    private lateinit var spinnerLbPolicy: Spinner
    private lateinit var tvCaseMetaType: TextView
    private lateinit var tvCaseMetaId: TextView
    private lateinit var tvCaseMetaCitation: TextView
    private lateinit var ivScanPreview: ImageView
    private lateinit var btnDiagnose: Button
    private lateinit var layoutVerdict: LinearLayout
    private lateinit var tvVerdictTitle: TextView
    private lateinit var tvVerdictSubtitle: TextView
    private lateinit var tvConfidence: TextView
    private lateinit var tvNodeAssigned: TextView
    private lateinit var tvLatency: TextView
    private lateinit var tvFindingsBody: TextView
    private lateinit var tvConsole: TextView

    private val sessionId = "sess_mob_" + UUID.randomUUID().toString().substring(0, 8)
    private var sessionRequestCount = 0
    private val coroutineScope = CoroutineScope(Dispatchers.Main + Job())

    private val pathologyKeys = arrayOf(
        "MODEL_01_PNEUMONIA",
        "MODEL_02_MELANOMA",
        "MODEL_03_GLIOMA",
        "MODEL_04_RETINOPATHY",
        "MODEL_05_CARCINOMA",
        "MODEL_06_FRACTURE",
        "MODEL_07_COVID19",
        "MODEL_08_TUBERCULOSIS",
        "MODEL_09_CATARACT",
        "MODEL_10_GLAUCOMA"
    )

    private val pathologyDisplay = arrayOf(
        "01. Pneumonia & Infiltrates (Chest X-Ray)",
        "02. Cutaneous Melanoma (Dermoscopy)",
        "03. Brain Glioma & Neoplasms (Brain MRI T1/T2)",
        "04. Diabetic Retinopathy (Digital Fundus)",
        "05. Breast Carcinoma (B-Mode Ultrasound)",
        "06. Bone Fracture (Extremity Radiography)",
        "07. COVID-19 Viral Pneumonitis (Chest CT / X-Ray)",
        "08. Pulmonary Tuberculosis (Chest Radiography)",
        "09. Ocular Cataract & Lens Opacity (Slit-Lamp)",
        "10. Glaucomatous Neuropathy (Optic Disc Photography)"
    )

    private val lbPolicies = arrayOf(
        "SPECIALIZED_ROUTING" to "Specialized Routing (Dedicated Language Cubes)",
        "ROUND_ROBIN" to "Round Robin (Cyclic Fair Distribution)",
        "LEAST_LOAD" to "Least Load (Lowest Active Concurrency)"
    )

    private val globalCatalog = ArrayList<TestCase>()
    private val currentFilteredCases = ArrayList<TestCase>()
    private var activeCase: TestCase? = null

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)

        etHost = findViewById(R.id.etHost)
        etPort = findViewById(R.id.etPort)
        etTopic = findViewById(R.id.etTopic)
        btnPresetCloud = findViewById(R.id.btnPresetCloud)
        btnPresetLocalTcp = findViewById(R.id.btnPresetLocalTcp)
        tvSessionId = findViewById(R.id.tvSessionId)
        spinnerPathology = findViewById(R.id.spinnerPathology)
        spinnerTestCase = findViewById(R.id.spinnerTestCase)
        spinnerLbPolicy = findViewById(R.id.spinnerLbPolicy)
        tvCaseMetaType = findViewById(R.id.tvCaseMetaType)
        tvCaseMetaId = findViewById(R.id.tvCaseMetaId)
        tvCaseMetaCitation = findViewById(R.id.tvCaseMetaCitation)
        ivScanPreview = findViewById(R.id.ivScanPreview)
        btnDiagnose = findViewById(R.id.btnDiagnose)
        layoutVerdict = findViewById(R.id.layoutVerdict)
        tvVerdictTitle = findViewById(R.id.tvVerdictTitle)
        tvVerdictSubtitle = findViewById(R.id.tvVerdictSubtitle)
        tvConfidence = findViewById(R.id.tvConfidence)
        tvNodeAssigned = findViewById(R.id.tvNodeAssigned)
        tvLatency = findViewById(R.id.tvLatency)
        tvFindingsBody = findViewById(R.id.tvFindingsBody)
        tvConsole = findViewById(R.id.tvConsole)

        updateSessionBadge()

        // Setup Connection Presets
        btnPresetCloud.setOnClickListener {
            etHost.setText("http://10.0.2.2")
            etPort.setText("8080")
            etTopic.setText("cola_modelo_top10")
            appendLog("[Preset] Active Target: Emulator HTTP Gateway (10.0.2.2:8080).")
            fetchRemoteCatalogAsync()
        }

        btnPresetLocalTcp.setOnClickListener {
            etHost.setText("10.0.2.2")
            etPort.setText("9000")
            etTopic.setText("cola_modelo_top10")
            appendLog("[Preset] Active Target: Emulator TCP Gateway (10.0.2.2:9000).")
        }

        // Setup Pathology Spinner
        val pathAdapter = ArrayAdapter(this, android.R.layout.simple_spinner_dropdown_item, pathologyDisplay)
        spinnerPathology.adapter = pathAdapter
        spinnerPathology.onItemSelectedListener = object : AdapterView.OnItemSelectedListener {
            override fun onItemSelected(parent: AdapterView<*>?, view: View?, position: Int, id: Long) {
                onPathologyChanged(position)
            }
            override fun onNothingSelected(parent: AdapterView<*>?) {}
        }

        // Setup Load Balancer Spinner
        val lbDisplayList = lbPolicies.map { it.second }
        val lbAdapter = ArrayAdapter(this, android.R.layout.simple_spinner_dropdown_item, lbDisplayList)
        spinnerLbPolicy.adapter = lbAdapter

        // Setup Test Case Spinner Listener
        spinnerTestCase.onItemSelectedListener = object : AdapterView.OnItemSelectedListener {
            override fun onItemSelected(parent: AdapterView<*>?, view: View?, position: Int, id: Long) {
                onTestCaseChanged(position)
            }
            override fun onNothingSelected(parent: AdapterView<*>?) {}
        }

        btnDiagnose.setOnClickListener {
            dispatchDiagnosis()
        }

        // Seed Canonical Catalog for all 10 pathologies
        seedCanonicalCatalog()
        onPathologyChanged(0)

        // Try to fetch expanded catalog from active gateway
        fetchRemoteCatalogAsync()
    }

    private fun updateSessionBadge() {
        tvSessionId.text = "${sessionId.uppercase()} | $sessionRequestCount tests"
    }

    private fun seedCanonicalCatalog() {
        globalCatalog.clear()
        for (i in pathologyKeys.indices) {
            val key = pathologyKeys[i]
            val name = pathologyDisplay[i]

            // 1. Confirmed Pathology Sample
            globalCatalog.add(
                TestCase(
                    caseId = "${key}_CASE_01_PATH",
                    modelId = key,
                    caseTitle = "Confirmed Clinical Case: $name",
                    sampleType = "PATHOLOGY_CONFIRMED",
                    groundTruth = "PATHOLOGY DETECTED (POSITIVE)",
                    modality = "Standard Medical Radiography (512×512 HD)",
                    citation = "AI Cubes Multi-Centric Cohort (2026)"
                )
            )

            // 2. Normal Control Sample
            globalCatalog.add(
                TestCase(
                    caseId = "${key}_CASE_02_NORM",
                    modelId = key,
                    caseTitle = "Normal Control Study: $name",
                    sampleType = "NORMAL_CONTROL",
                    groundTruth = "NORMAL ANATOMICAL BASELINE",
                    modality = "Standard Medical Radiography (512×512 HD)",
                    citation = "AI Cubes Multi-Centric Cohort (2026)"
                )
            )
        }
    }

    private fun fetchRemoteCatalogAsync() {
        val host = etHost.text.toString().trim()
        val port = etPort.text.toString().trim().toIntOrNull() ?: 8080
        val isHttp = host.startsWith("http://") || host.startsWith("https://") || port == 443 || port == 80 || port == 8080
        if (!isHttp) return

        coroutineScope.launch {
            withContext(Dispatchers.IO) {
                try {
                    var endpointUrl = host
                    if (!endpointUrl.startsWith("http://") && !endpointUrl.startsWith("https://")) {
                        endpointUrl = if (port == 443) "https://$endpointUrl" else "http://$endpointUrl:$port"
                    }
                    endpointUrl = endpointUrl.trimEnd('/') + "/api/test-catalog"

                    val url = URL(endpointUrl)
                    val conn = url.openConnection() as HttpURLConnection
                    conn.connectTimeout = 5000
                    conn.readTimeout = 7000
                    conn.requestMethod = "GET"

                    if (conn.responseCode in 200..299) {
                        val text = conn.inputStream.bufferedReader().use { it.readText() }
                        val jsonArr = JSONArray(text)
                        val fetchedList = ArrayList<TestCase>()

                        for (i in 0 until jsonArr.length()) {
                            val obj = jsonArr.getJSONObject(i)
                            val cid = obj.optString("case_id")
                            val mid = obj.optString("model_id")
                            if (cid.isNotEmpty() && mid.isNotEmpty()) {
                                fetchedList.add(
                                    TestCase(
                                        caseId = cid,
                                        modelId = mid,
                                        caseTitle = obj.optString("case_title", cid),
                                        sampleType = obj.optString("sample_type", "PATHOLOGY_CONFIRMED"),
                                        groundTruth = obj.optString("ground_truth", "PATHOLOGY DETECTED"),
                                        modality = obj.optString("modality", "Radiography (512×512 HD)"),
                                        citation = obj.optString("citation", "Clinical Benchmark Cohort"),
                                        imageB64 = obj.optString("image_b64", null)
                                    )
                                )
                            }
                        }

                        if (fetchedList.isNotEmpty()) {
                            withContext(Dispatchers.Main) {
                                globalCatalog.clear()
                                globalCatalog.addAll(fetchedList)
                                appendLog("[Catalog] Loaded ${fetchedList.size} hold-out clinical cases from server.")
                                val currentPathIdx = spinnerPathology.selectedItemPosition
                                onPathologyChanged(if (currentPathIdx >= 0) currentPathIdx else 0)
                            }
                        }
                    }
                    conn.disconnect()
                } catch (ignored: Exception) {}
            }
        }
    }

    private fun onPathologyChanged(position: Int) {
        val selectedModel = pathologyKeys[position]
        currentFilteredCases.clear()

        for (tc in globalCatalog) {
            if (tc.modelId == selectedModel || tc.caseId.contains(selectedModel)) {
                currentFilteredCases.add(tc)
            }
        }

        val caseDisplayNames = ArrayList<String>()
        for (i in currentFilteredCases.indices) {
            val tc = currentFilteredCases[i]
            val isPos = tc.groundTruth.contains("PATHOLOGY") || tc.sampleType.contains("PATHOLOGY")
            val tag = if (isPos) "[Pathology]" else "[Normal Control]"
            caseDisplayNames.add("Sample ${i + 1}: $tag ${tc.caseTitle}")
        }

        if (caseDisplayNames.isEmpty()) {
            caseDisplayNames.add("No canonical samples available")
        }

        val caseAdapter = ArrayAdapter(this, android.R.layout.simple_spinner_dropdown_item, caseDisplayNames)
        spinnerTestCase.adapter = caseAdapter
        if (currentFilteredCases.isNotEmpty()) {
            spinnerTestCase.setSelection(0)
            onTestCaseChanged(0)
        }
    }

    private fun onTestCaseChanged(position: Int) {
        if (position < 0 || position >= currentFilteredCases.size) return
        activeCase = currentFilteredCases[position]
        val tc = activeCase ?: return

        val isPos = tc.groundTruth.contains("PATHOLOGY") || tc.sampleType.contains("PATHOLOGY")
        tvCaseMetaType.text = if (isPos) "[CONFIRMED PATHOLOGY (POSITIVE)]" else "[NORMAL ANATOMICAL BASELINE]"
        tvCaseMetaType.setTextColor(if (isPos) Color.parseColor("#F87171") else Color.parseColor("#34D399"))
        tvCaseMetaId.text = "ID: ${tc.caseId}"
        tvCaseMetaCitation.text = "Source: ${tc.citation}"

        renderCaseImage(tc, isPos)
    }

    private fun renderCaseImage(tc: TestCase, isPositive: Boolean) {
        if (!tc.imageB64.isNullOrEmpty()) {
            try {
                var cleanB64 = tc.imageB64
                if (cleanB64.contains(",")) {
                    cleanB64 = cleanB64.substringAfter(",")
                }
                val decodedBytes = Base64.decode(cleanB64, Base64.DEFAULT)
                val bmp = BitmapFactory.decodeByteArray(decodedBytes, 0, decodedBytes.size)
                if (bmp != null) {
                    ivScanPreview.setImageBitmap(bmp)
                    return
                }
            } catch (ignored: Exception) {}
        }

        // High-Definition Synthetic Scan Generator matching the exact pathology
        val bmp = Bitmap.createBitmap(256, 256, Bitmap.Config.ARGB_8888)
        val seed = Math.abs(tc.modelId.hashCode())
        val rnd = java.util.Random(seed.toLong())

        for (y in 0 until 256) {
            for (x in 0 until 256) {
                val dist = hypot((x - 128).toDouble(), (y - 128).toDouble())
                var base = 30.0 + 175.0 * exp(-(dist * dist) / (2.0 * 70.0 * 70.0)) + 12.0 * sin(x / 7.0)
                if (isPositive && hypot((x - 150).toDouble(), (y - 110).toDouble()) < 32.0) {
                    base = Math.min(255.0, base + 55.0)
                }
                val b = Math.max(10.0, Math.min(255.0, base + rnd.nextDouble() * 6.0)).toInt()
                bmp.setPixel(x, y, Color.rgb(b, b, b))
            }
        }
        ivScanPreview.setImageBitmap(bmp)
    }

    private fun dispatchDiagnosis() {
        val tc = activeCase ?: return
        val host = etHost.text.toString().trim()
        val port = etPort.text.toString().trim().toIntOrNull() ?: 443
        val topic = etTopic.text.toString().trim().ifEmpty { "cola_modelo_top10" }
        val lbPolicy = lbPolicies[spinnerLbPolicy.selectedItemPosition].first

        btnDiagnose.isEnabled = false
        btnDiagnose.text = "PROCESSING IN CLUSTER..."
        appendLog("[Dispatch] Routing ${tc.modelId} to $host:$port (Policy: $lbPolicy)...")

        val isHttp = host.startsWith("http://") || host.startsWith("https://") || port == 443 || port == 80 || port == 8080

        coroutineScope.launch {
            val startTime = System.currentTimeMillis()
            var resultJson: JSONObject? = null
            var errorMsg: String? = null

            withContext(Dispatchers.IO) {
                try {
                    val req = JSONObject().apply {
                        put("client_id", "CLI_ANDROID_WORKSTATION")
                        put("session_id", sessionId)
                        put("token_auth", "TOKEN_ANDROID_DEV")
                        put("model_id", tc.modelId)
                        put("case_id", tc.caseId)
                        put("target_queue", topic)
                        put("rabbit_topic", topic)
                        put("execution_mode", "PARALLEL_DISTRIBUTED")
                        put("load_balancer_policy", lbPolicy)
                    }

                    if (isHttp) {
                        var endpointUrl = host
                        if (!endpointUrl.startsWith("http://") && !endpointUrl.startsWith("https://")) {
                            endpointUrl = if (port == 443) "https://$endpointUrl" else "http://$endpointUrl:$port"
                        }
                        endpointUrl = endpointUrl.trimEnd('/') + "/api/diagnose"

                        val url = URL(endpointUrl)
                        val conn = url.openConnection() as HttpURLConnection
                        conn.requestMethod = "POST"
                        conn.setRequestProperty("Content-Type", "application/json; charset=UTF-8")
                        conn.setRequestProperty("User-Agent", "AICubes-Android/2.0")
                        conn.connectTimeout = 8000
                        conn.readTimeout = 14000
                        conn.doOutput = true

                        OutputStreamWriter(conn.outputStream, StandardCharsets.UTF_8).use { it.write(req.toString()) }

                        val responseCode = conn.responseCode
                        val inputStream = if (responseCode in 200..299) conn.inputStream else (conn.errorStream ?: conn.inputStream)
                        val responseText = inputStream.bufferedReader().use { it.readText() }
                        conn.disconnect()

                        if (responseText.isNotEmpty()) {
                            resultJson = JSONObject(responseText)
                        } else {
                            errorMsg = "Empty response received from HTTP endpoint (Code $responseCode)."
                        }
                    } else {
                        val cleanHost = if (host.contains(":")) host.split(":")[0] else host
                        val socket = Socket()
                        socket.connect(InetSocketAddress(cleanHost, port), 5000)
                        socket.soTimeout = 12000

                        val writer = OutputStreamWriter(socket.getOutputStream(), StandardCharsets.UTF_8)
                        writer.write(req.toString() + "\n")
                        writer.flush()

                        val reader = BufferedReader(InputStreamReader(socket.getInputStream(), StandardCharsets.UTF_8))
                        val line = reader.readLine()
                        socket.close()

                        if (!line.isNullOrEmpty()) {
                            resultJson = JSONObject(line)
                        } else {
                            errorMsg = "Empty response received from Gateway socket."
                        }
                    }
                } catch (e: Exception) {
                    errorMsg = "Communication failure: ${e.message}"
                }
            }

            val elapsed = System.currentTimeMillis() - startTime
            btnDiagnose.isEnabled = true
            btnDiagnose.text = "RUN DISTRIBUTED DIAGNOSIS"

            sessionRequestCount++
            updateSessionBadge()

            if (resultJson != null) {
                renderDiagnosticResults(resultJson!!, elapsed, tc.modelId)
            } else {
                tvVerdictTitle.text = "CONNECTION ERROR / REJECTED"
                tvVerdictTitle.setTextColor(Color.parseColor("#EF4444"))
                tvVerdictSubtitle.text = errorMsg ?: "Failed to reach backend gateway."
                tvConfidence.text = "—"
                tvNodeAssigned.text = "—"
                tvLatency.text = "—"
                tvFindingsBody.text = "Request could not be routed to the cluster: $errorMsg"
                appendLog("[-] Error: $errorMsg")
            }
        }
    }

    private fun renderDiagnosticResults(res: JSONObject, elapsedMs: Long, modelId: String) {
        val status = res.optString("status", "UNKNOWN")
        val diag = res.optString("diagnosis", "")
        val isIndeterminate = status == "OUTAGE" || status == "MODEL_UNAVAILABLE" || diag == "INDETERMINATE"
        val isPositive = !isIndeterminate && (diag.contains("PATOLOGIA") || diag.contains("PATHOLOGY") || diag.contains("POSITIVE"))
        val conf = res.optDouble("confidence", 0.0)
        val cube = res.optString("assigned_cube", res.optString("worker_node_id", "CUBE_AUTO"))
        val lang = res.optString("cube_language_short", res.optString("programming_language", "Native"))
        val cubeType = res.optString("cube_type", "Dedicated")
        val findings = res.optString("clinical_findings", "Inference processed successfully across dedicated worker node.")
        val err = res.optString("error", "")

        if (isIndeterminate) {
            tvVerdictTitle.text = "SERVICE UNAVAILABLE / INDETERMINATE"
            tvVerdictTitle.setTextColor(Color.parseColor("#EAB308"))
            tvVerdictSubtitle.text = if (err.isNotEmpty()) err else "All AI compute nodes for this pathology are offline or disabled."
            tvConfidence.text = "—"
            tvNodeAssigned.text = "—"
            tvLatency.text = "$elapsedMs ms"
            tvFindingsBody.text = "Quorum Consensus: No operational compute nodes responded within admissible timeout."
            appendLog("[-] Indeterminate ($elapsedMs ms): $err")
        } else if (status == "SUCCESS" || diag.isNotEmpty()) {
            val color = if (isPositive) Color.parseColor("#F87171") else Color.parseColor("#34D399")
            tvVerdictTitle.text = if (isPositive) "PATHOLOGY FINDING DETECTED" else "NORMAL ANATOMICAL BASELINE"
            tvVerdictTitle.setTextColor(color)
            tvVerdictSubtitle.text = if (isPositive)
                "Inference identified structural abnormalities consistent with confirmed clinical pathology."
            else
                "No focal lesions or structural deviations identified; conforms to healthy baseline."

            tvConfidence.text = String.format(java.util.Locale.US, "%.1f%%", conf * 100)
            tvNodeAssigned.text = "$cube ($lang • $cubeType)"
            tvLatency.text = "$elapsedMs ms"
            tvFindingsBody.text = findings

            val tag = if (isPositive) "PATHOLOGY" else "NORMAL"
            appendLog(String.format("[✓] %s -> %s (Conf: %.1f%%, %s in %d ms)", modelId, tag, conf * 100, cube, elapsedMs))
        } else {
            tvVerdictTitle.text = "REQUEST REJECTED"
            tvVerdictTitle.setTextColor(Color.parseColor("#EF4444"))
            tvVerdictSubtitle.text = if (err.isNotEmpty()) err else "Cluster rejected transaction."
            tvConfidence.text = "—"
            tvNodeAssigned.text = "—"
            tvLatency.text = "$elapsedMs ms"
            tvFindingsBody.text = "Rejection details: $err"
            appendLog("[-] Rejected: $err")
        }
    }

    private fun appendLog(msg: String) {
        val current = tvConsole.text.toString()
        val lines = current.split("\n").filter { it.isNotBlank() }.takeLast(5).joinToString("\n")
        tvConsole.text = "$lines\n$msg"
    }

    override fun onDestroy() {
        super.onDestroy()
        coroutineScope.cancel()
    }
}
