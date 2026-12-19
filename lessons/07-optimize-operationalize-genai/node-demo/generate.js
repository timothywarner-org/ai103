if (require('node:fs').existsSync('.env')) process.loadEnvFile();
const { AzureOpenAI } = require('openai');

async function main() {
  const endpoint = process.env.AZURE_OPENAI_ENDPOINT;
  const apiKey = process.env.AZURE_OPENAI_KEY;
  const deployment = process.env.AZURE_OPENAI_DEPLOYMENT;
  const apiVersion = process.env.OPENAI_API_VERSION || '2024-10-21';
  if (!endpoint || !apiKey || !deployment) {
    throw new Error('Set AZURE_OPENAI_ENDPOINT, AZURE_OPENAI_KEY, and AZURE_OPENAI_DEPLOYMENT.');
  }

  const client = new AzureOpenAI({ endpoint, apiKey, deployment, apiVersion });
  const prompt = process.argv.slice(2).join(' ') || 'Tell me a joke.';
  const result = await client.chat.completions.create({
    model: deployment,
    messages: [{ role: 'user', content: prompt }],
  });
  console.log(result.choices[0]?.message.content?.trim() ?? '');
}

main().catch(error => {
  console.error(error.message);
  process.exitCode = 1;
});
