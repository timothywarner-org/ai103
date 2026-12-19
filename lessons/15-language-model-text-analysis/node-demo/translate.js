if (require('node:fs').existsSync('.env')) process.loadEnvFile();
const { default: createTranslator, isUnexpected } = require('@azure-rest/ai-translation-text');

async function main() {
  const endpoint = process.env.TRANSLATOR_ENDPOINT;
  const key = process.env.TRANSLATOR_KEY;
  const region = process.env.TRANSLATOR_REGION;
  if (!endpoint || !key || !region) {
    throw new Error('Set TRANSLATOR_ENDPOINT, TRANSLATOR_KEY, and TRANSLATOR_REGION.');
  }

  const client = createTranslator(endpoint, { key, region });
  const text = process.argv[2] || 'Hello world';
  const response = await client.path('/translate').post({
    body: { inputs: [{ text, targets: [{ language: 'fr' }] }] },
  });
  if (isUnexpected(response)) {
    throw new Error(response.body.error?.message ?? `Translator returned HTTP ${response.status}.`);
  }
  console.log(JSON.stringify(response.body, null, 2));
}

main().catch(error => {
  console.error(error.message);
  process.exitCode = 1;
});
