if (require('node:fs').existsSync('.env')) process.loadEnvFile();
const fs = require('node:fs/promises');

async function main() {
  const endpoint = process.env.CUSTOM_VISION_ENDPOINT;
  const key = process.env.CUSTOM_VISION_PREDICTION_KEY;
  const projectId = process.env.CUSTOM_VISION_PROJECT_ID;
  const publishedName = process.env.CUSTOM_VISION_PUBLISHED_NAME;
  const imagePath = process.argv[2];
  if (!imagePath) throw new Error('Usage: node app.js <imagePath>');
  if (!endpoint || !key || !projectId || !publishedName) {
    throw new Error('Set the CUSTOM_VISION endpoint, prediction key, project ID, and published name.');
  }

  const project = encodeURIComponent(projectId);
  const iteration = encodeURIComponent(publishedName);
  const url = new URL(`/customvision/v3.1/prediction/${project}/classify/iterations/${iteration}/image`, endpoint);
  const response = await fetch(url, {
    method: 'POST',
    headers: { 'Prediction-Key': key, 'Content-Type': 'application/octet-stream' },
    body: await fs.readFile(imagePath),
  });
  if (!response.ok) throw new Error(`Custom Vision returned HTTP ${response.status}.`);
  const result = await response.json();
  for (const prediction of result.predictions) {
    console.log(`${prediction.tagName}: ${(prediction.probability * 100).toFixed(2)}%`);
  }
}

main().catch(error => {
  console.error(error.message);
  process.exitCode = 1;
});
