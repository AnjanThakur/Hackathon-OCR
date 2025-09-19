const mongoose = require('mongoose');

const entitySchema = new mongoose.Schema({
    text: String,
    label: String
});

const reportSchema = new mongoose.Schema({
    filename: String,
    text: String,
    entities: [entitySchema],
    createdAt: { type: Date, default: Date.now }
});

module.exports = mongoose.model('Report', reportSchema);
