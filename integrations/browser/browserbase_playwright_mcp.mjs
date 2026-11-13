/**
 * Task-scoped Browserbase session host for Microsoft's official Playwright MCP.
 *
 * Stdout is reserved for MCP protocol traffic. Diagnostics go only to stderr.
 */

import { spawn } from 'node:child_process';
import { pathToFileURL } from 'node:url';
import path from 'node:path';

const required = (name) => {
  const value = process.env[name]?.trim();
  if (!value) throw new Error(`Missing required environment variable: ${name}`);
  return value;
};

const boundedInteger = (name, fallback, minimum, maximum) => {
  const raw = process.env[name]?.trim();
  if (!raw) return fallback;
  const value = Number(raw);
  if (!Number.isInteger(value) || value < minimum || value > maximum) {
    throw new Error(`${name} must be an integer from ${minimum} through ${maximum}.`);
  }
  return value;
};

const optionalRegion = () => {
  const value = process.env.BROWSERBASE_REGION?.trim();
  if (!value) return undefined;
  const supported = new Set(['us-west-2', 'us-east-1', 'eu-central-1', 'ap-southeast-1']);
  if (!supported.has(value)) throw new Error('BROWSERBASE_REGION is not supported.');
  return value;
};

const allowedDomains = () => {
  const values = (process.env.BROWSERBASE_ALLOWED_DOMAINS ?? '')
    .split(',')
    .map((value) => value.trim().toLowerCase())
    .filter(Boolean);
  for (const value of values) {
    if (!/^(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)*[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$/.test(value)) {
      throw new Error('BROWSERBASE_ALLOWED_DOMAINS contains an invalid domain.');
    }
  }
  return [...new Set(values)];
};

const harnessRoot = required('VED_AI_HARNESS_ROOT');
const apiKey = required('BROWSERBASE_API_KEY');
const projectId = required('BROWSERBASE_PROJECT_ID');
const sdkUrl = pathToFileURL(path.join(harnessRoot, 'node_modules', '@browserbasehq', 'sdk', 'index.mjs'));
const { default: Browserbase } = await import(sdkUrl.href);
const client = new Browserbase({ apiKey, maxRetries: 0, timeout: 30000 });

const browserSettings = {
  allowedDomains: allowedDomains(),
  ignoreCertificateErrors: false,
  logSession: false,
  recordSession: false,
  solveCaptchas: true,
};
const contextId = process.env.BROWSERBASE_CONTEXT_ID?.trim();
if (contextId) {
  browserSettings.context = {
    id: contextId,
    persist: process.env.BROWSERBASE_CONTEXT_PERSIST === '1',
  };
}

let session;
let child;
let closing;

const release = async () => {
  if (closing) return closing;
  closing = (async () => {
    if (session) {
      try {
        await client.sessions.update(session.id, { status: 'REQUEST_RELEASE', projectId });
      } catch (error) {
        process.stderr.write(`Browser session cleanup failed: ${error?.message ?? 'unknown error'}\n`);
      }
    }
  })();
  return closing;
};

const stop = (signal) => {
  if (child && child.exitCode === null) child.kill(signal);
};

for (const signal of ['SIGINT', 'SIGTERM']) {
  process.on(signal, () => stop(signal));
}

try {
  session = await client.sessions.create({
    projectId,
    keepAlive: false,
    api_timeout: boundedInteger('BROWSERBASE_SESSION_TIMEOUT_SECONDS', 120, 60, 21600),
    region: optionalRegion(),
    browserSettings,
    userMetadata: { application: 'Ved-AI', runtime: 'Harness' },
  });

  const cli = path.join(harnessRoot, 'node_modules', '@playwright', 'mcp', 'cli.js');
  child = spawn(process.execPath, [
    cli,
    '--headless',
    '--isolated',
    '--no-webmcp',
    '--codegen',
    'none',
    '--image-responses',
    'allow',
    '--redact-url-params',
    'access_token,auth,code,key,session,token',
    '--timeout-action',
    '10000',
    '--timeout-navigation',
    '30000',
  ], {
    cwd: process.cwd(),
    env: { ...process.env, PLAYWRIGHT_MCP_CDP_ENDPOINT: session.connectUrl },
    stdio: 'inherit',
    windowsHide: true,
  });

  const exit = await new Promise((resolve, reject) => {
    child.once('error', reject);
    child.once('exit', (code, signal) => resolve({ code, signal }));
  });
  await release();
  if (exit.signal) process.exitCode = 1;
  else process.exitCode = exit.code ?? 1;
} catch (error) {
  await release();
  process.stderr.write(`Browser MCP startup failed: ${error?.message ?? 'unknown error'}\n`);
  process.exitCode = 1;
}

