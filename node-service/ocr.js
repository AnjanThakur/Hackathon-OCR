const fs = require('fs');
const axios = require('axios');
const FormData = require('form-data');

async function callPythonNER(filePath, originalname) {
    const form = new FormData();
    form.append('file', fs.createReadStream(filePath), originalname);  // Pass originalname here to preserve extension
    console.log("Form==>", form);

    try {
        const response = await axios.post('http://hackathon-ocr-server-py-production.up.railway.app/extract-entities', form, {
            headers: form.getHeaders()
        });
        return response.data; // { filename: "...", pages: [...] }
    } catch (err) {
        console.error("Python NER API error:", err.message);
        return null;
    }
}

module.exports = { callPythonNER };