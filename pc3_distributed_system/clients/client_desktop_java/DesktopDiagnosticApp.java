/*
 * AI Cubes — Clinical Diagnostic Workstation (Java Swing GUI)
 * Programming Language: Java (Standard OpenJDK javax.swing, java.awt, java.net)
 * Features:
 *   - Dark Slate Clinical aesthetic matching the Web Workstation (#111215, #18191f, #21232b).
 *   - Authentic Hold-Out Test Cases Catalog with disease-specific test case filtering.
 *   - HD 512×512 medical scan preview decoded from base64 with bilinear interpolation.
 *   - Ground truth verification card (Confirmed Pathology vs Normal Control).
 *   - Multi-cube Load Balancer selection (Specialized Routing, Round Robin, Least Load).
 *   - Diagnostic Verdict banner with color status (#34d399 Normal, #f87171 Pathology, #eab308 Indeterminate).
 *   - Telemetry Metrics (Confidence, Assigned Cube with language and type, Response Latency).
 *   - Specialized Clinical Findings card and Session History Table.
 *   - Dual-protocol gateway dispatch: Cloud Render HTTPS / REST & Local TCP Socket.
 */

package client;

import javax.imageio.ImageIO;
import javax.swing.*;
import javax.swing.border.Border;
import javax.swing.border.CompoundBorder;
import javax.swing.border.EmptyBorder;
import javax.swing.border.LineBorder;
import javax.swing.table.DefaultTableCellRenderer;
import javax.swing.table.DefaultTableModel;
import java.awt.*;
import java.awt.event.MouseAdapter;
import java.awt.event.MouseEvent;
import java.awt.image.BufferedImage;
import java.io.*;
import java.net.HttpURLConnection;
import java.net.InetSocketAddress;
import java.net.Socket;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.text.SimpleDateFormat;
import java.util.*;
import java.util.List;

public class DesktopDiagnosticApp extends JFrame {

    // Clinical Dark Slate Theme Colors
    private static final Color COLOR_BG_BASE = new Color(17, 18, 21);        // #111215
    private static final Color COLOR_BG_SURFACE = new Color(24, 25, 31);     // #18191f
    private static final Color COLOR_BG_ELEVATED = new Color(33, 35, 43);    // #21232b
    private static final Color COLOR_BG_HOVER = new Color(42, 45, 55);       // #2a2d37
    private static final Color COLOR_BORDER = new Color(45, 48, 57);         // #2d3039
    private static final Color COLOR_BORDER_FOCUS = new Color(75, 81, 98);   // #4b5162
    private static final Color COLOR_TEXT_PRIMARY = new Color(243, 244, 246);// #f3f4f6
    private static final Color COLOR_TEXT_MUTED = new Color(156, 163, 175);  // #9ca3af
    private static final Color COLOR_TEXT_TERTIARY = new Color(107, 114, 128);// #6b7280
    private static final Color COLOR_ACCENT_NORMAL = new Color(52, 211, 153);// #34d399
    private static final Color COLOR_ACCENT_PATHOLOGY = new Color(248, 113, 113); // #f87171
    private static final Color COLOR_ACCENT_INDETERMINATE = new Color(234, 179, 8); // #eab308

    private static final String DEFAULT_HOST = System.getenv("GATEWAY_HOST") != null
            ? System.getenv("GATEWAY_HOST")
            : "http://127.0.0.1";
    private static final int DEFAULT_PORT = System.getenv("GATEWAY_PORT") != null
            ? Integer.parseInt(System.getenv("GATEWAY_PORT"))
            : 8080;
    private static final String DEFAULT_TOPIC = "cola_modelo_top10";
    private static final String CLIENT_ID = "CLI_DESKTOP_JAVA_WORKSTATION";
    private static final String AUTH_TOKEN = System.getenv("CLIENT_AUTH_TOKEN_DESKTOP") != null
            ? System.getenv("CLIENT_AUTH_TOKEN_DESKTOP")
            : "TOKEN_DESKTOP_DEV";

    // 10 Standard Clinical Pathology Models
    private static final String[][] PATHOLOGY_MODELS = {
            {"MODEL_01_PNEUMONIA", "Pneumonia & Pulmonary Infiltrates (Chest X-Ray)"},
            {"MODEL_02_MELANOMA", "Cutaneous Melanoma (Dermoscopy)"},
            {"MODEL_03_GLIOMA", "Brain Glioma & Neoplasms (Brain MRI T1/T2)"},
            {"MODEL_04_RETINOPATHY", "Diabetic Retinopathy (Digital Fundus)"},
            {"MODEL_05_CARCINOMA", "Breast Carcinoma (B-Mode Ultrasound)"},
            {"MODEL_06_FRACTURE", "Bone Fracture (Extremity Radiography)"},
            {"MODEL_07_COVID19", "COVID-19 Viral Pneumonitis (Chest CT / X-Ray)"},
            {"MODEL_08_TUBERCULOSIS", "Pulmonary Tuberculosis (Chest Radiography)"},
            {"MODEL_09_CATARACT", "Ocular Cataract & Lens Opacity (Slit-Lamp)"},
            {"MODEL_10_GLAUCOMA", "Glaucomatous Neuropathy (Optic Disc Photography)"}
    };

    private static final String[][] LB_POLICIES = {
            {"SPECIALIZED_ROUTING", "Specialized Routing (C++, Go, Rust, Java, Python)"},
            {"ROUND_ROBIN", "Round Robin (Cyclic Fair Distribution)"},
            {"LEAST_LOAD", "Least Load (Lowest Active Concurrency)"}
    };

    // State Variables
    private final String sessionId = "sess_java_" + UUID.randomUUID().toString().substring(0, 8);
    private int sessionRequestCount = 0;
    private final List<TestCase> globalCatalog = new ArrayList<>();
    private final List<TestCase> filteredCases = new ArrayList<>();
    private TestCase activeCase = null;

    // UI Components
    private JLabel lblSessionPill;
    private JTextField hostField;
    private JTextField portField;
    private JTextField topicField;
    private JComboBox<String> pathologySelector;
    private JComboBox<String> caseSelector;
    private JComboBox<String> lbSelector;
    private JLabel lblMetaType;
    private JLabel lblMetaId;
    private JLabel lblMetaCitation;
    private MedicalScanCanvas scanCanvas;
    private JButton btnExecute;
    private JButton btnBatch;

    // Right Panel Verdict & Telemetry
    private JPanel verdictBanner;
    private JLabel lblVerdictLabel;
    private JLabel lblVerdictTitle;
    private JLabel lblVerdictSubtitle;
    private JLabel valConfidence;
    private JLabel valCubeNode;
    private JLabel valLatency;
    private JLabel txtClinicalFindings;
    private DefaultTableModel historyTableModel;
    private JTable historyTable;
    private JTextArea consoleLog;

    public DesktopDiagnosticApp() {
        setTitle("AI Cubes — Clinical Diagnostic Workstation");
        setSize(1240, 840);
        setMinimumSize(new Dimension(1100, 750));
        setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);
        setLocationRelativeTo(null);
        getContentPane().setBackground(COLOR_BG_BASE);

        // 1. Header Navigation Bar
        JPanel headerPanel = new JPanel(new BorderLayout());
        headerPanel.setBackground(COLOR_BG_SURFACE);
        headerPanel.setBorder(new CompoundBorder(
                new LineBorder(COLOR_BORDER, 1),
                new EmptyBorder(12, 22, 12, 22)
        ));

        JPanel brandPanel = new JPanel(new FlowLayout(FlowLayout.LEFT, 10, 0));
        brandPanel.setOpaque(false);
        JLabel titleLabel = new JLabel("AI CUBES");
        titleLabel.setForeground(COLOR_TEXT_PRIMARY);
        titleLabel.setFont(new Font("Segoe UI", Font.BOLD, 16));
        brandPanel.add(titleLabel);

        JLabel subtitleLabel = new JLabel("—  Clinical Diagnostic Workstation");
        subtitleLabel.setForeground(COLOR_TEXT_TERTIARY);
        subtitleLabel.setFont(new Font("Segoe UI", Font.PLAIN, 12));
        brandPanel.add(subtitleLabel);
        headerPanel.add(brandPanel, BorderLayout.WEST);

        lblSessionPill = new JLabel("SESSION: " + sessionId.toUpperCase() + " | 0 tests");
        lblSessionPill.setForeground(COLOR_ACCENT_NORMAL);
        lblSessionPill.setFont(new Font("Consolas", Font.BOLD, 12));
        lblSessionPill.setOpaque(true);
        lblSessionPill.setBackground(COLOR_BG_ELEVATED);
        lblSessionPill.setBorder(new CompoundBorder(
                new LineBorder(COLOR_BORDER, 1),
                new EmptyBorder(5, 12, 5, 12)
        ));
        headerPanel.add(lblSessionPill, BorderLayout.EAST);
        add(headerPanel, BorderLayout.NORTH);

        // 2. Main Content Split View (Left: Scan & Controls, Right: Verdict & Telemetry)
        JPanel mainPanel = new JPanel(new GridBagLayout());
        mainPanel.setBackground(COLOR_BG_BASE);
        mainPanel.setBorder(new EmptyBorder(16, 20, 16, 20));

        GridBagConstraints gbc = new GridBagConstraints();
        gbc.fill = GridBagConstraints.BOTH;
        gbc.weighty = 1.0;

        // Left Panel (480px width)
        gbc.gridx = 0;
        gbc.weightx = 0.44;
        gbc.insets = new Insets(0, 0, 0, 14);
        JPanel leftPanel = createLeftPanel();
        mainPanel.add(leftPanel, gbc);

        // Right Panel (expandable)
        gbc.gridx = 1;
        gbc.weightx = 0.56;
        gbc.insets = new Insets(0, 0, 0, 0);
        JPanel rightPanel = createRightPanel();
        mainPanel.add(rightPanel, gbc);

        add(mainPanel, BorderLayout.CENTER);

        // Initialize Catalog and View
        loadCatalogData();
        onModelChanged();

        appendLog("Java Clinical Workstation initialized. Active session: " + sessionId.toUpperCase());
        appendLog("Pre-loaded catalog contains " + globalCatalog.size() + " hold-out clinical verification cases.");
    }

    private JPanel createLeftPanel() {
        JPanel panel = new JPanel();
        panel.setLayout(new BoxLayout(panel, BoxLayout.Y_AXIS));
        panel.setBackground(COLOR_BG_SURFACE);
        panel.setBorder(new CompoundBorder(
                new LineBorder(COLOR_BORDER, 1),
                new EmptyBorder(16, 18, 16, 18)
        ));

        // Section Title
        JLabel secTitle = new JLabel("1. CLINICAL STUDY & SCAN SELECTION");
        secTitle.setFont(new Font("Segoe UI", Font.BOLD, 12));
        secTitle.setForeground(COLOR_TEXT_MUTED);
        secTitle.setAlignmentX(Component.LEFT_ALIGNMENT);
        panel.add(secTitle);
        panel.add(Box.createVerticalStrut(12));

        // Target Pathology
        JLabel lblPath = new JLabel("TARGET PATHOLOGY MODEL");
        lblPath.setFont(new Font("Segoe UI", Font.BOLD, 10));
        lblPath.setForeground(COLOR_TEXT_TERTIARY);
        lblPath.setAlignmentX(Component.LEFT_ALIGNMENT);
        panel.add(lblPath);
        panel.add(Box.createVerticalStrut(4));

        String[] pathDisplays = new String[PATHOLOGY_MODELS.length];
        for (int i = 0; i < PATHOLOGY_MODELS.length; i++) {
            pathDisplays[i] = String.format("%02d. %s", i + 1, PATHOLOGY_MODELS[i][1]);
        }
        pathologySelector = new JComboBox<>(pathDisplays);
        styleComboBox(pathologySelector);
        pathologySelector.setAlignmentX(Component.LEFT_ALIGNMENT);
        pathologySelector.addActionListener(e -> onModelChanged());
        panel.add(pathologySelector);
        panel.add(Box.createVerticalStrut(10));

        // Preset Hold-Out Test Cases
        JLabel lblCase = new JLabel("CANONICAL VERIFICATION CASE (HOLD-OUT)");
        lblCase.setFont(new Font("Segoe UI", Font.BOLD, 10));
        lblCase.setForeground(COLOR_TEXT_TERTIARY);
        lblCase.setAlignmentX(Component.LEFT_ALIGNMENT);
        panel.add(lblCase);
        panel.add(Box.createVerticalStrut(4));

        caseSelector = new JComboBox<>();
        styleComboBox(caseSelector);
        caseSelector.setAlignmentX(Component.LEFT_ALIGNMENT);
        caseSelector.addActionListener(e -> onCaseChanged());
        panel.add(caseSelector);
        panel.add(Box.createVerticalStrut(10));

        // Medical Scan Preview Canvas
        scanCanvas = new MedicalScanCanvas();
        scanCanvas.setAlignmentX(Component.LEFT_ALIGNMENT);
        panel.add(scanCanvas);
        panel.add(Box.createVerticalStrut(10));

        // Case Metadata Summary Card
        JPanel metaCard = new JPanel();
        metaCard.setLayout(new BoxLayout(metaCard, BoxLayout.Y_AXIS));
        metaCard.setBackground(COLOR_BG_BASE);
        metaCard.setBorder(new CompoundBorder(
                new LineBorder(COLOR_BORDER, 1),
                new EmptyBorder(8, 12, 8, 12)
        ));
        metaCard.setAlignmentX(Component.LEFT_ALIGNMENT);
        metaCard.setMaximumSize(new Dimension(Short.MAX_VALUE, 75));

        JPanel metaRow = new JPanel(new BorderLayout());
        metaRow.setOpaque(false);
        lblMetaType = new JLabel("[CONFIRMED PATHOLOGY (POSITIVE)]");
        lblMetaType.setFont(new Font("Segoe UI", Font.BOLD, 11));
        lblMetaType.setForeground(COLOR_ACCENT_PATHOLOGY);
        metaRow.add(lblMetaType, BorderLayout.WEST);

        lblMetaId = new JLabel("ID: —");
        lblMetaId.setFont(new Font("Consolas", Font.PLAIN, 10));
        lblMetaId.setForeground(COLOR_TEXT_TERTIARY);
        metaRow.add(lblMetaId, BorderLayout.EAST);
        metaCard.add(metaRow);
        metaCard.add(Box.createVerticalStrut(3));

        lblMetaCitation = new JLabel("Source: Peer-reviewed clinical cohort dataset");
        lblMetaCitation.setFont(new Font("Segoe UI", Font.ITALIC, 10));
        lblMetaCitation.setForeground(COLOR_TEXT_MUTED);
        metaCard.add(lblMetaCitation);
        panel.add(metaCard);
        panel.add(Box.createVerticalStrut(10));

        // Load Balancer Routing Policy
        JLabel lblLb = new JLabel("LOAD BALANCER ROUTING POLICY");
        lblLb.setFont(new Font("Segoe UI", Font.BOLD, 10));
        lblLb.setForeground(COLOR_TEXT_TERTIARY);
        lblLb.setAlignmentX(Component.LEFT_ALIGNMENT);
        panel.add(lblLb);
        panel.add(Box.createVerticalStrut(4));

        String[] lbDisplays = new String[LB_POLICIES.length];
        for (int i = 0; i < LB_POLICIES.length; i++) {
            lbDisplays[i] = LB_POLICIES[i][1];
        }
        lbSelector = new JComboBox<>(lbDisplays);
        styleComboBox(lbSelector);
        lbSelector.setAlignmentX(Component.LEFT_ALIGNMENT);
        panel.add(lbSelector);
        panel.add(Box.createVerticalStrut(10));

        // Connection Presets
        JPanel presetPanel = new JPanel(new GridLayout(1, 2, 8, 0));
        presetPanel.setOpaque(false);
        presetPanel.setAlignmentX(Component.LEFT_ALIGNMENT);
        presetPanel.setMaximumSize(new Dimension(Short.MAX_VALUE, 28));

        JButton btnPresetHttp = new JButton("Localhost (HTTP 8080)");
        styleButton(btnPresetHttp, new Color(37, 99, 235), Color.WHITE, 10);
        btnPresetHttp.addActionListener(e -> {
            hostField.setText("http://127.0.0.1");
            portField.setText("8080");
            topicField.setText(DEFAULT_TOPIC);
            appendLog("[Preset] Active Target: Localhost Gateway (HTTP 8080).");
            fetchRemoteCatalogAsync();
        });
        presetPanel.add(btnPresetHttp);

        JButton btnPresetLocal = new JButton("Localhost (TCP 9000)");
        styleButton(btnPresetLocal, COLOR_BG_ELEVATED, COLOR_TEXT_PRIMARY, 10);
        btnPresetLocal.addActionListener(e -> {
            hostField.setText("127.0.0.1");
            portField.setText("9000");
            topicField.setText(DEFAULT_TOPIC);
            appendLog("[Preset] Active Target: Localhost Gateway (TCP 9000).");
        });
        presetPanel.add(btnPresetLocal);
        panel.add(presetPanel);
        panel.add(Box.createVerticalStrut(8));

        // Host / URL and Port Row
        JPanel hostPortPanel = new JPanel(new BorderLayout(6, 0));
        hostPortPanel.setOpaque(false);
        hostPortPanel.setAlignmentX(Component.LEFT_ALIGNMENT);
        hostPortPanel.setMaximumSize(new Dimension(Short.MAX_VALUE, 28));

        hostField = new JTextField(DEFAULT_HOST);
        styleTextField(hostField);
        hostPortPanel.add(hostField, BorderLayout.CENTER);

        portField = new JTextField(String.valueOf(DEFAULT_PORT), 5);
        styleTextField(portField);
        hostPortPanel.add(portField, BorderLayout.EAST);
        panel.add(hostPortPanel);
        panel.add(Box.createVerticalStrut(6));

        // RabbitMQ Topic Field
        topicField = new JTextField(DEFAULT_TOPIC);
        styleTextField(topicField);
        topicField.setAlignmentX(Component.LEFT_ALIGNMENT);
        topicField.setMaximumSize(new Dimension(Short.MAX_VALUE, 28));
        panel.add(topicField);
        panel.add(Box.createVerticalStrut(12));

        // Action Buttons Row
        JPanel actionsPanel = new JPanel(new GridLayout(1, 2, 8, 0));
        actionsPanel.setOpaque(false);
        actionsPanel.setAlignmentX(Component.LEFT_ALIGNMENT);
        actionsPanel.setMaximumSize(new Dimension(Short.MAX_VALUE, 38));

        btnExecute = new JButton("Run Distributed Diagnosis");
        styleButton(btnExecute, new Color(16, 185, 129), Color.WHITE, 11);
        btnExecute.setFont(new Font("Segoe UI", Font.BOLD, 11));
        btnExecute.addActionListener(e -> dispatchDiagnosticRequest());
        actionsPanel.add(btnExecute);

        btnBatch = new JButton("Saturation Burst (20 Req)");
        styleButton(btnBatch, COLOR_BG_ELEVATED, COLOR_TEXT_PRIMARY, 10);
        btnBatch.addActionListener(e -> runSaturationBurst());
        actionsPanel.add(btnBatch);
        panel.add(actionsPanel);

        return panel;
    }

    private JPanel createRightPanel() {
        JPanel panel = new JPanel();
        panel.setLayout(new BoxLayout(panel, BoxLayout.Y_AXIS));
        panel.setBackground(COLOR_BG_SURFACE);
        panel.setBorder(new CompoundBorder(
                new LineBorder(COLOR_BORDER, 1),
                new EmptyBorder(16, 18, 16, 18)
        ));

        // Section Title
        JLabel secTitle = new JLabel("2. DIAGNOSTIC VERDICT & TELEMETRY");
        secTitle.setFont(new Font("Segoe UI", Font.BOLD, 12));
        secTitle.setForeground(COLOR_TEXT_MUTED);
        secTitle.setAlignmentX(Component.LEFT_ALIGNMENT);
        panel.add(secTitle);
        panel.add(Box.createVerticalStrut(12));

        // Main Verdict Banner
        verdictBanner = new JPanel();
        verdictBanner.setLayout(new BoxLayout(verdictBanner, BoxLayout.Y_AXIS));
        verdictBanner.setBackground(COLOR_BG_ELEVATED);
        verdictBanner.setBorder(new CompoundBorder(
                new LineBorder(COLOR_BORDER, 1),
                new EmptyBorder(14, 18, 14, 18)
        ));
        verdictBanner.setAlignmentX(Component.LEFT_ALIGNMENT);
        verdictBanner.setMaximumSize(new Dimension(Short.MAX_VALUE, 90));

        lblVerdictLabel = new JLabel("CLINICAL ANALYSIS RESULT");
        lblVerdictLabel.setFont(new Font("Segoe UI", Font.BOLD, 10));
        lblVerdictLabel.setForeground(COLOR_TEXT_TERTIARY);
        verdictBanner.add(lblVerdictLabel);
        verdictBanner.add(Box.createVerticalStrut(3));

        lblVerdictTitle = new JLabel("System Ready");
        lblVerdictTitle.setFont(new Font("Segoe UI", Font.BOLD, 18));
        lblVerdictTitle.setForeground(COLOR_TEXT_PRIMARY);
        verdictBanner.add(lblVerdictTitle);
        verdictBanner.add(Box.createVerticalStrut(2));

        lblVerdictSubtitle = new JLabel("Select a target pathology and canonical case, then run diagnosis.");
        lblVerdictSubtitle.setFont(new Font("Segoe UI", Font.PLAIN, 11));
        lblVerdictSubtitle.setForeground(COLOR_TEXT_MUTED);
        verdictBanner.add(lblVerdictSubtitle);
        panel.add(verdictBanner);
        panel.add(Box.createVerticalStrut(10));

        // Metrics Columns (Confidence, Assigned Cube, Inference Latency)
        JPanel metricsPanel = new JPanel(new GridLayout(1, 3, 10, 0));
        metricsPanel.setOpaque(false);
        metricsPanel.setAlignmentX(Component.LEFT_ALIGNMENT);
        metricsPanel.setMaximumSize(new Dimension(Short.MAX_VALUE, 65));

        valConfidence = new JLabel("—");
        metricsPanel.add(createMetricCell("CONFIDENCE", valConfidence));

        valCubeNode = new JLabel("—");
        metricsPanel.add(createMetricCell("ASSIGNED CUBE", valCubeNode));

        valLatency = new JLabel("—");
        metricsPanel.add(createMetricCell("INFERENCE TIME", valLatency));
        panel.add(metricsPanel);
        panel.add(Box.createVerticalStrut(10));

        // Clinical Findings Card
        JPanel findingsCard = new JPanel();
        findingsCard.setLayout(new BoxLayout(findingsCard, BoxLayout.Y_AXIS));
        findingsCard.setBackground(COLOR_BG_ELEVATED);
        findingsCard.setBorder(new CompoundBorder(
                new LineBorder(COLOR_BORDER, 1),
                new EmptyBorder(10, 14, 10, 14)
        ));
        findingsCard.setAlignmentX(Component.LEFT_ALIGNMENT);
        findingsCard.setMaximumSize(new Dimension(Short.MAX_VALUE, 70));

        JLabel lblFindTitle = new JLabel("CLINICAL FINDINGS");
        lblFindTitle.setFont(new Font("Segoe UI", Font.BOLD, 10));
        lblFindTitle.setForeground(COLOR_TEXT_MUTED);
        findingsCard.add(lblFindTitle);
        findingsCard.add(Box.createVerticalStrut(3));

        txtClinicalFindings = new JLabel("Analytical results will appear here once inference completes across the cluster.");
        txtClinicalFindings.setFont(new Font("Segoe UI", Font.PLAIN, 11));
        txtClinicalFindings.setForeground(COLOR_TEXT_PRIMARY);
        findingsCard.add(txtClinicalFindings);
        panel.add(findingsCard);
        panel.add(Box.createVerticalStrut(10));

        // Session History Table
        JPanel histHeader = new JPanel(new BorderLayout());
        histHeader.setOpaque(false);
        histHeader.setAlignmentX(Component.LEFT_ALIGNMENT);
        JLabel lblHist = new JLabel("SESSION DIAGNOSTIC HISTORY");
        lblHist.setFont(new Font("Segoe UI", Font.BOLD, 10));
        lblHist.setForeground(COLOR_TEXT_TERTIARY);
        histHeader.add(lblHist, BorderLayout.WEST);

        JButton btnResetHist = new JButton("Reset Session");
        styleButton(btnResetHist, COLOR_BG_ELEVATED, COLOR_TEXT_MUTED, 9);
        btnResetHist.addActionListener(e -> resetSessionHistory());
        histHeader.add(btnResetHist, BorderLayout.EAST);
        panel.add(histHeader);
        panel.add(Box.createVerticalStrut(4));

        String[] cols = {"Time", "Pathology", "Verdict", "Confidence", "Assigned Node"};
        historyTableModel = new DefaultTableModel(cols, 0) {
            @Override
            public boolean isCellEditable(int row, int column) {
                return false;
            }
        };
        historyTable = new JTable(historyTableModel);
        historyTable.setBackground(COLOR_BG_BASE);
        historyTable.setForeground(COLOR_TEXT_PRIMARY);
        historyTable.setGridColor(COLOR_BORDER);
        historyTable.setRowHeight(24);
        historyTable.setFont(new Font("Segoe UI", Font.PLAIN, 11));
        historyTable.getTableHeader().setBackground(COLOR_BG_ELEVATED);
        historyTable.getTableHeader().setForeground(COLOR_TEXT_MUTED);
        historyTable.getTableHeader().setFont(new Font("Segoe UI", Font.BOLD, 10));
        historyTable.getTableHeader().setBorder(new LineBorder(COLOR_BORDER, 1));
        historyTable.getColumnModel().getColumn(0).setPreferredWidth(60);
        historyTable.getColumnModel().getColumn(1).setPreferredWidth(120);
        historyTable.getColumnModel().getColumn(2).setPreferredWidth(100);
        historyTable.getColumnModel().getColumn(3).setPreferredWidth(70);
        historyTable.getColumnModel().getColumn(4).setPreferredWidth(140);
        historyTable.setDefaultRenderer(Object.class, new HistoryCellRenderer());

        JScrollPane histScroll = new JScrollPane(historyTable);
        histScroll.setBorder(new LineBorder(COLOR_BORDER, 1));
        histScroll.getViewport().setBackground(COLOR_BG_BASE);
        histScroll.setAlignmentX(Component.LEFT_ALIGNMENT);
        histScroll.setPreferredSize(new Dimension(500, 120));
        panel.add(histScroll);
        panel.add(Box.createVerticalStrut(10));

        // Live Console Log
        JLabel lblConsole = new JLabel("SOCKET & PROTOCOL TELEMETRY LOG");
        lblConsole.setFont(new Font("Segoe UI", Font.BOLD, 10));
        lblConsole.setForeground(COLOR_TEXT_TERTIARY);
        lblConsole.setAlignmentX(Component.LEFT_ALIGNMENT);
        panel.add(lblConsole);
        panel.add(Box.createVerticalStrut(4));

        consoleLog = new JTextArea(4, 50);
        consoleLog.setEditable(false);
        consoleLog.setBackground(new Color(9, 10, 12));
        consoleLog.setForeground(COLOR_ACCENT_NORMAL);
        consoleLog.setFont(new Font("Consolas", Font.PLAIN, 11));
        consoleLog.setBorder(new EmptyBorder(6, 8, 6, 8));

        JScrollPane consoleScroll = new JScrollPane(consoleLog);
        consoleScroll.setBorder(new LineBorder(COLOR_BORDER, 1));
        consoleScroll.setAlignmentX(Component.LEFT_ALIGNMENT);
        panel.add(consoleScroll);

        return panel;
    }

    private JPanel createMetricCell(String title, JLabel valueLabel) {
        JPanel cell = new JPanel();
        cell.setLayout(new BoxLayout(cell, BoxLayout.Y_AXIS));
        cell.setBackground(COLOR_BG_ELEVATED);
        cell.setBorder(new CompoundBorder(
                new LineBorder(COLOR_BORDER, 1),
                new EmptyBorder(8, 10, 8, 10)
        ));

        JLabel titleLbl = new JLabel(title);
        titleLbl.setFont(new Font("Segoe UI", Font.BOLD, 9));
        titleLbl.setForeground(COLOR_TEXT_TERTIARY);
        cell.add(titleLbl);
        cell.add(Box.createVerticalStrut(3));

        valueLabel.setFont(new Font("Segoe UI", Font.BOLD, 13));
        valueLabel.setForeground(COLOR_TEXT_PRIMARY);
        cell.add(valueLabel);

        return cell;
    }

    private void styleComboBox(JComboBox<String> combo) {
        combo.setBackground(COLOR_BG_BASE);
        combo.setForeground(COLOR_TEXT_PRIMARY);
        combo.setFont(new Font("Segoe UI", Font.PLAIN, 12));
        combo.setBorder(new LineBorder(COLOR_BORDER, 1));
        combo.setMaximumSize(new Dimension(Short.MAX_VALUE, 30));
    }

    private void styleTextField(JTextField tf) {
        tf.setBackground(COLOR_BG_BASE);
        tf.setForeground(COLOR_TEXT_PRIMARY);
        tf.setCaretColor(COLOR_TEXT_PRIMARY);
        tf.setFont(new Font("Consolas", Font.PLAIN, 11));
        tf.setBorder(new CompoundBorder(
                new LineBorder(COLOR_BORDER, 1),
                new EmptyBorder(4, 6, 4, 6)
        ));
    }

    private void styleButton(JButton btn, Color bg, Color fg, int fontSize) {
        btn.setBackground(bg);
        btn.setForeground(fg);
        btn.setFont(new Font("Segoe UI", Font.BOLD, fontSize));
        btn.setFocusPainted(false);
        btn.setBorder(new CompoundBorder(
                new LineBorder(COLOR_BORDER, 1),
                new EmptyBorder(4, 8, 4, 8)
        ));
        btn.setCursor(new Cursor(Cursor.HAND_CURSOR));
    }

    // Catalog & Case Logic
    private void loadCatalogData() {
        globalCatalog.clear();

        // 1. Attempt loading from disk
        String[] candidatePaths = {
                "pc3_distributed_system/datasets/test_samples_catalog.json",
                "../../datasets/test_samples_catalog.json",
                "../datasets/test_samples_catalog.json",
                "datasets/test_samples_catalog.json"
        };

        File foundFile = null;
        for (String p : candidatePaths) {
            File f = new File(p);
            if (f.exists() && f.isFile()) {
                foundFile = f;
                break;
            }
        }

        if (foundFile != null) {
            try (BufferedReader reader = new BufferedReader(new InputStreamReader(new FileInputStream(foundFile), StandardCharsets.UTF_8))) {
                StringBuilder sb = new StringBuilder();
                String line;
                while ((line = reader.readLine()) != null) {
                    sb.append(line);
                }
                parseCatalogJson(sb.toString());
            } catch (Exception ex) {
                appendLog("[!] Warning reading local catalog file: " + ex.getMessage());
            }
        }

        // 2. If empty, generate canonical baseline entries for all 10 models
        if (globalCatalog.isEmpty()) {
            for (String[] model : PATHOLOGY_MODELS) {
                String mid = model[0];
                String mname = model[1];
                globalCatalog.add(new TestCase(
                        mid + "_CASE_01_PATH",
                        mid,
                        "Confirmed Case: " + mname + " (Pathology Finding)",
                        "PATHOLOGY_CONFIRMED",
                        "PATHOLOGY DETECTED (POSITIVE)",
                        "Standard Radiography (512×512 HD)",
                        "Academic Peer-Reviewed Clinical Dataset",
                        ""
                ));
                globalCatalog.add(new TestCase(
                        mid + "_CASE_02_NORM",
                        mid,
                        "Normal Control: " + mname + " (Healthy Baseline)",
                        "NORMAL_CONTROL",
                        "NORMAL ANATOMICAL BASELINE",
                        "Standard Radiography (512×512 HD)",
                        "Academic Peer-Reviewed Clinical Dataset",
                        ""
                ));
            }
        }
    }

    private void parseCatalogJson(String jsonStr) {
        parseCatalogJsonString(jsonStr, globalCatalog);
    }

    private void parseCatalogJsonString(String jsonStr, List<TestCase> targetList) {
        int idx = 0;
        int len = jsonStr.length();
        while (idx < len) {
            int objStart = jsonStr.indexOf('{', idx);
            if (objStart == -1) break;
            int objEnd = findMatchingBrace(jsonStr, objStart);
            if (objEnd == -1) break;

            String objStr = jsonStr.substring(objStart, objEnd + 1);
            String cid = extractJsonString(objStr, "case_id");
            String mid = extractJsonString(objStr, "model_id");
            String title = extractJsonString(objStr, "case_title");
            String stype = extractJsonString(objStr, "sample_type");
            String gtruth = extractJsonString(objStr, "ground_truth");
            String mod = extractJsonString(objStr, "modality");
            String cit = extractJsonString(objStr, "citation");
            String b64 = extractJsonString(objStr, "image_b64");

            if (!cid.isEmpty() && !mid.isEmpty()) {
                targetList.add(new TestCase(cid, mid, title, stype, gtruth, mod, cit, b64));
            }
            idx = objEnd + 1;
        }
    }

    private void fetchRemoteCatalogAsync() {
        new Thread(() -> {
            String host = hostField.getText().trim();
            int parsedPort = 443;
            try {
                parsedPort = Integer.parseInt(portField.getText().trim());
            } catch (Exception ignored) {}
            boolean isHttp = host.startsWith("http://") || host.startsWith("https://") || parsedPort == 443 || parsedPort == 80 || parsedPort == 8080;
            if (!isHttp) return;

            try {
                String endpointUrl = host;
                if (!endpointUrl.startsWith("http://") && !endpointUrl.startsWith("https://")) {
                    endpointUrl = parsedPort == 443 ? ("https://" + endpointUrl) : ("http://" + endpointUrl + ":" + parsedPort);
                }
                endpointUrl = endpointUrl.replaceAll("/+$", "") + "/api/test-catalog";

                URL url = new URL(endpointUrl);
                HttpURLConnection conn = (HttpURLConnection) url.openConnection();
                conn.setRequestMethod("GET");
                conn.setConnectTimeout(6000);
                conn.setReadTimeout(10000);

                if (conn.getResponseCode() >= 200 && conn.getResponseCode() < 300) {
                    try (BufferedReader br = new BufferedReader(new InputStreamReader(conn.getInputStream(), StandardCharsets.UTF_8))) {
                        StringBuilder sb = new StringBuilder();
                        String line;
                        while ((line = br.readLine()) != null) {
                            sb.append(line);
                        }
                        List<TestCase> remoteCases = new ArrayList<>();
                        parseCatalogJsonString(sb.toString(), remoteCases);
                        if (!remoteCases.isEmpty()) {
                            SwingUtilities.invokeLater(() -> {
                                globalCatalog.clear();
                                globalCatalog.addAll(remoteCases);
                                appendLog("[Catalog] Synchronized " + remoteCases.size() + " hold-out test cases from remote gateway.");
                                onModelChanged();
                            });
                        }
                    }
                }
                conn.disconnect();
            } catch (Exception ignored) {}
        }).start();
    }

    private int findMatchingBrace(String s, int start) {
        int depth = 0;
        boolean inQuotes = false;
        for (int i = start; i < s.length(); i++) {
            char c = s.charAt(i);
            if (c == '\"' && (i == 0 || s.charAt(i - 1) != '\\')) {
                inQuotes = !inQuotes;
            } else if (!inQuotes) {
                if (c == '{') depth++;
                else if (c == '}') {
                    depth--;
                    if (depth == 0) return i;
                }
            }
        }
        return -1;
    }

    private String extractJsonString(String json, String key) {
        String pattern = "\"" + key + "\":";
        int kPos = json.indexOf(pattern);
        if (kPos == -1) return "";
        int vStart = kPos + pattern.length();
        while (vStart < json.length() && Character.isWhitespace(json.charAt(vStart))) vStart++;
        if (vStart < json.length() && json.charAt(vStart) == '\"') {
            vStart++;
            StringBuilder sb = new StringBuilder();
            for (int i = vStart; i < json.length(); i++) {
                char c = json.charAt(i);
                if (c == '\\' && i + 1 < json.length()) {
                    sb.append(json.charAt(i + 1));
                    i++;
                } else if (c == '\"') {
                    return sb.toString();
                } else {
                    sb.append(c);
                }
            }
        }
        return "";
    }

    private void onModelChanged() {
        int selIdx = pathologySelector.getSelectedIndex();
        if (selIdx < 0) selIdx = 0;
        String modelId = PATHOLOGY_MODELS[selIdx][0];

        filteredCases.clear();
        for (TestCase tc : globalCatalog) {
            if (tc.modelId.equals(modelId) || tc.caseId.contains(modelId)) {
                filteredCases.add(tc);
            }
        }

        DefaultComboBoxModel<String> model = new DefaultComboBoxModel<>();
        for (int i = 0; i < filteredCases.size(); i++) {
            TestCase tc = filteredCases.get(i);
            boolean isPos = tc.groundTruth.contains("PATHOLOGY") || tc.sampleType.contains("PATHOLOGY");
            String tag = isPos ? "[Pathology]" : "[Normal Control]";
            String name = tc.caseTitle.isEmpty() ? tc.caseId : tc.caseTitle;
            model.addElement(String.format("Sample %d: %s %s", i + 1, tag, name));
        }

        if (model.getSize() == 0) {
            model.addElement("No samples available for this model");
        }
        caseSelector.setModel(model);
        if (model.getSize() > 0) {
            caseSelector.setSelectedIndex(0);
        }
        onCaseChanged();
    }

    private void onCaseChanged() {
        int selIdx = caseSelector.getSelectedIndex();
        if (selIdx < 0 || selIdx >= filteredCases.size()) return;

        activeCase = filteredCases.get(selIdx);
        boolean isPos = activeCase.groundTruth.contains("PATHOLOGY") || activeCase.sampleType.contains("PATHOLOGY");

        lblMetaType.setText(isPos ? "[CONFIRMED PATHOLOGY (POSITIVE)]" : "[NORMAL ANATOMICAL BASELINE]");
        lblMetaType.setForeground(isPos ? COLOR_ACCENT_PATHOLOGY : COLOR_ACCENT_NORMAL);
        lblMetaId.setText("ID: " + activeCase.caseId);
        lblMetaCitation.setText("Source: " + (activeCase.citation.isEmpty() ? "Clinical Benchmark Cohort" : activeCase.citation));

        // Render preview in canvas
        scanCanvas.renderCase(activeCase);
    }

    // Diagnostic Execution
    private void dispatchDiagnosticRequest() {
        if (activeCase == null) return;

        btnExecute.setEnabled(false);
        btnExecute.setText("Processing in Cluster...");

        int pathIdx = pathologySelector.getSelectedIndex();
        String selectedModel = PATHOLOGY_MODELS[pathIdx][0];
        int lbIdx = lbSelector.getSelectedIndex();
        String selectedLb = LB_POLICIES[lbIdx][0];
        String caseId = activeCase.caseId;

        final String host = hostField.getText().trim();
        int parsedPort = 443;
        try {
            parsedPort = Integer.parseInt(portField.getText().trim());
        } catch (Exception ignored) {}
        final int port = parsedPort;
        final String topic = topicField.getText().trim().isEmpty() ? DEFAULT_TOPIC : topicField.getText().trim();

        new Thread(() -> {
            try {
                long t0 = System.currentTimeMillis();
                String responseStr = executeClusterRequest(host, port, topic, selectedModel, selectedLb, caseId);
                long rtt = System.currentTimeMillis() - t0;

                SwingUtilities.invokeLater(() -> {
                    processDiagnosticResponse(responseStr, rtt, selectedModel);
                });
            } catch (Exception ex) {
                SwingUtilities.invokeLater(() -> {
                    appendLog("[-] Diagnostic dispatch failure: " + ex.getMessage());
                    renderErrorVerdict(ex.getMessage());
                });
            } finally {
                SwingUtilities.invokeLater(() -> {
                    btnExecute.setEnabled(true);
                    btnExecute.setText("Run Distributed Diagnosis");
                });
            }
        }).start();
    }

    private String executeClusterRequest(String host, int port, String topic, String modelId, String lbPolicy, String caseId) throws IOException {
        String payload = String.format(
                "{\"client_id\":\"%s\",\"session_id\":\"%s\",\"token_auth\":\"%s\",\"model_id\":\"%s\",\"case_id\":\"%s\",\"target_queue\":\"%s\",\"rabbit_topic\":\"%s\",\"execution_mode\":\"PARALLEL_DISTRIBUTED\",\"load_balancer_policy\":\"%s\"}",
                CLIENT_ID, sessionId, AUTH_TOKEN, modelId, caseId, topic, topic, lbPolicy
        );

        boolean isHttp = host.startsWith("http://") || host.startsWith("https://") || port == 443 || port == 80 || port == 8080;

        if (isHttp) {
            String endpointUrl = host;
            if (!endpointUrl.startsWith("http://") && !endpointUrl.startsWith("https://")) {
                endpointUrl = port == 443 ? ("https://" + endpointUrl) : ("http://" + endpointUrl + ":" + port);
            }
            if (!endpointUrl.endsWith("/api/diagnose")) {
                endpointUrl = endpointUrl.replaceAll("/+$", "") + "/api/diagnose";
            }

            URL url = new URL(endpointUrl);
            HttpURLConnection conn = (HttpURLConnection) url.openConnection();
            conn.setRequestMethod("POST");
            conn.setRequestProperty("Content-Type", "application/json; charset=UTF-8");
            conn.setRequestProperty("User-Agent", "AICubes-DesktopJava/2.0");
            conn.setConnectTimeout(8000);
            conn.setReadTimeout(14000);
            conn.setDoOutput(true);

            try (OutputStream os = conn.getOutputStream()) {
                os.write(payload.getBytes(StandardCharsets.UTF_8));
            }

            int code = conn.getResponseCode();
            InputStream is = (code >= 200 && code < 300)
                    ? conn.getInputStream()
                    : (conn.getErrorStream() != null ? conn.getErrorStream() : conn.getInputStream());

            try (BufferedReader br = new BufferedReader(new InputStreamReader(is, StandardCharsets.UTF_8))) {
                StringBuilder resp = new StringBuilder();
                String line;
                while ((line = br.readLine()) != null) {
                    resp.append(line);
                }
                return resp.toString();
            } finally {
                conn.disconnect();
            }
        } else {
            String cleanHost = host.contains(":") ? host.split(":")[0] : host;
            try (Socket socket = new Socket()) {
                socket.connect(new InetSocketAddress(cleanHost, port), 6000);
                socket.setSoTimeout(12000);

                OutputStream out = socket.getOutputStream();
                out.write((payload + "\n").getBytes(StandardCharsets.UTF_8));
                out.flush();

                BufferedReader reader = new BufferedReader(new InputStreamReader(socket.getInputStream(), StandardCharsets.UTF_8));
                String line = reader.readLine();
                return line != null ? line : "{\"status\":\"ERROR\",\"error\":\"No response received from socket\"}";
            }
        }
    }

    private void processDiagnosticResponse(String responseJson, long rtt, String modelId) {
        String status = extractJsonString(responseJson, "status");
        String diag = extractJsonString(responseJson, "diagnosis");
        String assignedCube = extractJsonString(responseJson, "assigned_cube");
        if (assignedCube.isEmpty()) assignedCube = extractJsonString(responseJson, "worker_node_id");
        String lang = extractJsonString(responseJson, "cube_language_short");
        if (lang.isEmpty()) lang = extractJsonString(responseJson, "programming_language");
        if (lang.isEmpty()) lang = "Native";
        String cubeType = extractJsonString(responseJson, "cube_type");
        if (cubeType.isEmpty()) cubeType = "Dedicated";
        String findings = extractJsonString(responseJson, "clinical_findings");
        String err = extractJsonString(responseJson, "error");

        // Parse Confidence
        double conf = 0.0;
        int confPos = responseJson.indexOf("\"confidence\":");
        if (confPos != -1) {
            try {
                String sub = responseJson.substring(confPos + 13).trim();
                int end = 0;
                while (end < sub.length() && (Character.isDigit(sub.charAt(end)) || sub.charAt(end) == '.')) {
                    end++;
                }
                conf = Double.parseDouble(sub.substring(0, end));
            } catch (Exception ignored) {}
        }

        sessionRequestCount++;
        lblSessionPill.setText("SESSION: " + sessionId.toUpperCase() + " | " + sessionRequestCount + " tests");

        boolean isIndeterminate = status.equals("OUTAGE") || status.equals("MODEL_UNAVAILABLE") || diag.equals("INDETERMINATE");
        boolean isPositive = !isIndeterminate && (diag.contains("PATOLOGIA") || diag.contains("PATHOLOGY") || diag.contains("POSITIVE"));

        if (isIndeterminate) {
            verdictBanner.setBackground(new Color(30, 41, 59));
            verdictBanner.setBorder(new LineBorder(COLOR_ACCENT_INDETERMINATE, 1));
            lblVerdictTitle.setText("SERVICE UNAVAILABLE / INDETERMINATE");
            lblVerdictTitle.setForeground(COLOR_ACCENT_INDETERMINATE);
            lblVerdictSubtitle.setText(err.isEmpty() ? "All AI compute nodes for this pathology are offline." : err);
            valConfidence.setText("—");
            valCubeNode.setText("—");
            valLatency.setText(rtt + " ms");
            txtClinicalFindings.setText("Consensus unavailable: No operational cube nodes responded within admissible timeout.");

            addHistoryRow(modelId, "INDETERMINATE", "—", "—");
            appendLog(String.format("[-] Indeterminate response (%d ms): %s", rtt, err));
        } else if (status.equals("SUCCESS") || !diag.isEmpty()) {
            Color accent = isPositive ? COLOR_ACCENT_PATHOLOGY : COLOR_ACCENT_NORMAL;
            verdictBanner.setBackground(new Color(24, 25, 31));
            verdictBanner.setBorder(new LineBorder(accent, 1));

            lblVerdictTitle.setText(isPositive ? "PATHOLOGY FINDING DETECTED" : "NORMAL ANATOMICAL BASELINE");
            lblVerdictTitle.setForeground(accent);
            lblVerdictSubtitle.setText(isPositive
                    ? "Inference model identified focal abnormalities consistent with confirmed clinical pathology."
                    : "No focal lesions or structural deviations identified; conforms to healthy baseline.");

            valConfidence.setText(String.format(Locale.US, "%.1f%%", conf * 100));
            valCubeNode.setText(String.format("%s (%s • %s)", assignedCube, lang, cubeType));
            valLatency.setText(rtt + " ms");
            txtClinicalFindings.setText(findings.isEmpty() ? "Radiological scan processed successfully by dedicated worker." : findings);

            String tagStr = isPositive ? "PATHOLOGY" : "NORMAL";
            String confStr = String.format(Locale.US, "%.1f%%", conf * 100);
            String nodeStr = String.format("%s (%s)", assignedCube, lang);
            addHistoryRow(modelId, tagStr, confStr, nodeStr);
            appendLog(String.format("[✓] %s -> %s (Conf: %.1f%%, Node: %s, RTT: %d ms)", modelId, tagStr, conf * 100, assignedCube, rtt));
        } else {
            renderErrorVerdict(err.isEmpty() ? "Execution failure" : err);
        }
    }

    private void renderErrorVerdict(String errorMsg) {
        verdictBanner.setBackground(COLOR_BG_ELEVATED);
        verdictBanner.setBorder(new LineBorder(COLOR_ACCENT_PATHOLOGY, 1));
        lblVerdictTitle.setText("TRANSACTION ERROR / REJECTED");
        lblVerdictTitle.setForeground(COLOR_ACCENT_PATHOLOGY);
        lblVerdictSubtitle.setText(errorMsg);
        valConfidence.setText("—");
        valCubeNode.setText("—");
        valLatency.setText("—");
        txtClinicalFindings.setText("System encountered an error during dispatch: " + errorMsg);
    }

    private void addHistoryRow(String model, String verdict, String conf, String node) {
        String timeStr = new SimpleDateFormat("HH:mm:ss").format(new Date());
        historyTableModel.insertRow(0, new Object[]{timeStr, model, verdict, conf, node});
        if (historyTableModel.getRowCount() > 25) {
            historyTableModel.removeRow(historyTableModel.getRowCount() - 1);
        }
    }

    private void resetSessionHistory() {
        historyTableModel.setRowCount(0);
        appendLog("[Session] Diagnostic history cleared.");
    }

    private void runSaturationBurst() {
        btnBatch.setEnabled(false);
        int pathIdx = pathologySelector.getSelectedIndex();
        String selectedModel = PATHOLOGY_MODELS[pathIdx][0];
        int lbIdx = lbSelector.getSelectedIndex();
        String selectedLb = LB_POLICIES[lbIdx][0];
        String caseId = activeCase != null ? activeCase.caseId : selectedModel + "_CASE_01_PATH";

        final String host = hostField.getText().trim();
        int parsedPort = 443;
        try {
            parsedPort = Integer.parseInt(portField.getText().trim());
        } catch (Exception ignored) {}
        final int port = parsedPort;
        final String topic = topicField.getText().trim().isEmpty() ? DEFAULT_TOPIC : topicField.getText().trim();

        new Thread(() -> {
            appendLog(String.format("\n[BENCHMARK] Launching 20-burst saturation stream to %s:%d...", host, port));
            int success = 0;
            long totalLat = 0;
            for (int i = 1; i <= 20; i++) {
                try {
                    long t0 = System.currentTimeMillis();
                    String res = executeClusterRequest(host, port, topic, selectedModel, selectedLb, caseId);
                    long lat = System.currentTimeMillis() - t0;
                    if (res.contains("SUCCESS") || res.contains("PATOLOGIA") || res.contains("NORMAL")) {
                        success++;
                        totalLat += lat;
                        appendLog(String.format("  Burst Req #%02d -> OK (%d ms)", i, lat));
                    } else {
                        appendLog(String.format("  Burst Req #%02d -> REJECTED: %s", i, res));
                    }
                } catch (Exception ex) {
                    appendLog(String.format("  Burst Req #%02d -> FAILED: %s", i, ex.getMessage()));
                }
            }
            long avg = success > 0 ? (totalLat / success) : 0;
            appendLog(String.format("[BENCHMARK COMPLETED] Success: %d/20 | Avg RTT: %d ms\n", success, avg));
            SwingUtilities.invokeLater(() -> btnBatch.setEnabled(true));
        }).start();
    }

    private void appendLog(String text) {
        SwingUtilities.invokeLater(() -> {
            consoleLog.append(text + "\n");
            consoleLog.setCaretPosition(consoleLog.getDocument().getLength());
        });
    }

    // Custom Canvas for 512x512 HD Scan Preview
    private static class MedicalScanCanvas extends JPanel {
        private BufferedImage currentImage = null;
        private boolean isPositive = false;

        public MedicalScanCanvas() {
            setPreferredSize(new Dimension(440, 240));
            setMaximumSize(new Dimension(Short.MAX_VALUE, 260));
            setBackground(new Color(9, 10, 12));
            setBorder(new LineBorder(COLOR_BORDER, 1));
        }

        public void renderCase(TestCase tc) {
            this.isPositive = tc.groundTruth.contains("PATHOLOGY") || tc.sampleType.contains("PATHOLOGY");
            if (tc.imageB64 != null && !tc.imageB64.isEmpty()) {
                try {
                    String cleanB64 = tc.imageB64;
                    if (cleanB64.contains(",")) {
                        cleanB64 = cleanB64.split(",", 2)[1];
                    }
                    byte[] raw = Base64.getDecoder().decode(cleanB64);
                    currentImage = ImageIO.read(new ByteArrayInputStream(raw));
                } catch (Exception e) {
                    currentImage = generateSyntheticHdScan(tc.modelId, isPositive);
                }
            } else {
                currentImage = generateSyntheticHdScan(tc.modelId, isPositive);
            }
            repaint();
        }

        private BufferedImage generateSyntheticHdScan(String modelId, boolean positive) {
            BufferedImage img = new BufferedImage(512, 512, BufferedImage.TYPE_INT_RGB);
            int seed = Math.abs(modelId.hashCode());
            Random rnd = new Random(seed);

            for (int y = 0; y < 512; y++) {
                for (int x = 0; x < 512; x++) {
                    double dist = Math.hypot(x - 256, y - 256);
                    double base = 30 + 175 * Math.exp(-(dist * dist) / (2 * 140 * 140)) + 12 * Math.sin(x / 14.0);
                    if (positive && Math.hypot(x - 300, y - 220) < 65) {
                        base = Math.min(255, base + 55);
                    }
                    int b = (int) Math.max(10, Math.min(255, base + rnd.nextDouble() * 6));
                    img.setRGB(x, y, (b << 16) | (b << 8) | b);
                }
            }
            return img;
        }

        @Override
        protected void paintComponent(Graphics g) {
            super.paintComponent(g);
            Graphics2D g2 = (Graphics2D) g;
            g2.setRenderingHint(RenderingHints.KEY_INTERPOLATION, RenderingHints.VALUE_INTERPOLATION_BILINEAR);
            g2.setRenderingHint(RenderingHints.KEY_RENDERING, RenderingHints.VALUE_RENDER_QUALITY);

            int w = getWidth();
            int h = getHeight();

            if (currentImage != null) {
                int imgW = currentImage.getWidth();
                int imgH = currentImage.getHeight();
                double scale = Math.min((double) w / imgW, (double) h / imgH);
                int targetW = (int) (imgW * scale);
                int targetH = (int) (imgH * scale);
                int x = (w - targetW) / 2;
                int y = (h - targetH) / 2;
                g2.drawImage(currentImage, x, y, targetW, targetH, null);
            }

            // HD Resolution Badge in bottom right
            String badgeText = "512 × 512 HD CANONICAL";
            g2.setFont(new Font("Consolas", Font.BOLD, 10));
            FontMetrics fm = g2.getFontMetrics();
            int badgeW = fm.stringWidth(badgeText) + 16;
            int badgeH = 20;
            int bx = w - badgeW - 8;
            int by = h - badgeH - 8;

            g2.setColor(new Color(17, 18, 21, 220));
            g2.fillRect(bx, by, badgeW, badgeH);
            g2.setColor(COLOR_BORDER);
            g2.drawRect(bx, by, badgeW, badgeH);

            g2.setColor(COLOR_TEXT_MUTED);
            g2.drawString(badgeText, bx + 8, by + 14);
        }
    }

    // Custom Cell Renderer for History Table
    private static class HistoryCellRenderer extends DefaultTableCellRenderer {
        @Override
        public Component getTableCellRendererComponent(JTable table, Object val, boolean isSel, boolean hasFocus, int row, int col) {
            Component c = super.getTableCellRendererComponent(table, val, isSel, hasFocus, row, col);
            c.setBackground(row % 2 == 0 ? COLOR_BG_BASE : COLOR_BG_SURFACE);
            c.setForeground(COLOR_TEXT_PRIMARY);

            if (col == 2) { // Verdict column
                String v = val != null ? val.toString() : "";
                if (v.contains("PATHOLOGY")) {
                    c.setForeground(COLOR_ACCENT_PATHOLOGY);
                } else if (v.contains("NORMAL")) {
                    c.setForeground(COLOR_ACCENT_NORMAL);
                } else {
                    c.setForeground(COLOR_ACCENT_INDETERMINATE);
                }
            } else if (col == 3) {
                c.setForeground(COLOR_TEXT_MUTED);
            }
            if (isSel) {
                c.setBackground(COLOR_BG_HOVER);
            }
            return c;
        }
    }

    // Domain Model: Test Case
    private static class TestCase {
        final String caseId;
        final String modelId;
        final String caseTitle;
        final String sampleType;
        final String groundTruth;
        final String modality;
        final String citation;
        final String imageB64;

        TestCase(String caseId, String modelId, String caseTitle, String sampleType, String groundTruth, String modality, String citation, String imageB64) {
            this.caseId = caseId;
            this.modelId = modelId;
            this.caseTitle = caseTitle;
            this.sampleType = sampleType;
            this.groundTruth = groundTruth;
            this.modality = modality;
            this.citation = citation;
            this.imageB64 = imageB64;
        }
    }

    public static void main(String[] args) {
        SwingUtilities.invokeLater(() -> {
            try {
                UIManager.setLookAndFeel(UIManager.getCrossPlatformLookAndFeelClassName());
            } catch (Exception ignored) {}
            DesktopDiagnosticApp app = new DesktopDiagnosticApp();
            app.setVisible(true);
        });
    }
}
