import axios from "axios";

const API_BASE = "http://localhost:5000";

export async function generateDataset(prompt, numSamples) {
  try {
    const res = await axios.post(`${API_BASE}/generate-dataset`, {
      prompt,
      num_samples: numSamples,
    });
    return res.data || {}; // always return an object
  } catch (err) {
    console.error("Error generating dataset:", err);
    return {}; // fallback empty object
  }
}

export async function listDatasets() {
  try {
    const res = await axios.get(`${API_BASE}/datasets`);
    return Array.isArray(res.data) ? res.data : []; // always return array
  } catch (err) {
    console.error("Error fetching datasets:", err);
    return [];
  }
}

export async function downloadDataset(id) {
  window.location.href = `${API_BASE}/datasets/${id}`;
}

export async function deleteDataset(id) {
  try {
    await axios.delete(`${API_BASE}/datasets/${id}`);
  } catch (err) {
    console.error("Error deleting dataset:", err);
  }
}
