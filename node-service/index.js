const express = require('express');
const multer = require('multer');
const fs = require('fs');
const path = require('path');
const { callPythonNER } = require('./ocr');
const db = require('./db');

const app = express();
const PORT = 4000;

// Upload configuration
const upload = multer({ dest: 'uploads/' });

// POST route to handle report uploads
app.post('/upload-report', upload.single('file'), async (req, res) => {
  try {
    if (!req.file) return res.status(400).json({ error: 'No file uploaded' });

    const filePath = req.file.path;
    console.log("Filepath==>", filePath);

    // Call Python NER service, passing originalname
    const nerData = await callPythonNER(filePath, req.file.originalname);

    // Delete the uploaded file after processing
    fs.unlinkSync(filePath);

    if (!nerData) return res.status(500).json({ error: 'index.js=NER service failed' });

    // Save report in-memory
    const report = {
      id: Date.now(),
      filename: req.file.originalname,
      ocr_text: nerData.ocr_text,  // Note: Your Python response has "pages" array, not "text". Adjust if needed.
      extracted_entities: nerData.extracted_entities,  // Adjust based on Python response structure.
      createdAt: new Date()
    };
    db.reports.push(report);

    res.json(report);
  } catch (err) {
    console.error(err);
    res.status(500).json({ error: 'Failed to process file' });
  }
});

// Optional: get all reports
app.get('/reports', (req, res) => {
  res.json(db.reports);
});

app.listen(PORT, () => {
  console.log(`Node server running on http://localhost:${PORT}`);
});