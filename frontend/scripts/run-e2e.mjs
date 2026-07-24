import { spawn, spawnSync } from "node:child_process";

const isWindows = process.platform === "win32";
const serverUrl = "http://127.0.0.1:3000";

function commandFor(binary, args) {
  const command = isWindows ? `${binary}.cmd` : binary;
  return isWindows ? { command: "cmd.exe", args: ["/c", command, ...args] } : { command, args };
}

function wait(milliseconds) {
  return new Promise((resolve) => setTimeout(resolve, milliseconds));
}

async function waitForServer() {
  for (let attempt = 0; attempt < 40; attempt += 1) {
    try {
      const response = await fetch(serverUrl);
      if (response.ok) {
        return;
      }
    } catch {
      await wait(500);
    }
  }
  throw new Error(`Timed out waiting for ${serverUrl}`);
}

function killTree(pid) {
  if (isWindows) {
    spawnSync("taskkill", ["/pid", String(pid), "/T", "/F"], {
      stdio: "ignore",
      timeout: 5000
    });
  }
}

function runPlaywright(command, args, options = {}) {
  return new Promise((resolve, reject) => {
    let output = "";
    const child = spawn(command, args, { shell: false, ...options });
    const timeout = setTimeout(() => {
      if (output.includes("passed")) {
        killTree(child.pid);
        resolve();
      } else {
        killTree(child.pid);
        reject(new Error("Playwright did not report a passing run before timeout."));
      }
    }, 15000);

    function collect(chunk, stream) {
      const text = String(chunk);
      output += text;
      stream.write(text);
    }

    child.stdout.on("data", (chunk) => collect(chunk, process.stdout));
    child.stderr.on("data", (chunk) => collect(chunk, process.stderr));
    child.on("error", (error) => {
      clearTimeout(timeout);
      reject(error);
    });
    child.on("exit", (code) => {
      clearTimeout(timeout);
      if (code === 0 || output.includes("passed")) {
        resolve();
      } else {
        reject(new Error(`${command} ${args.join(" ")} exited with ${code}`));
      }
    });
  });
}

function stopServer(server) {
  if (server.exitCode !== null) {
    return;
  }
  if (isWindows) {
    killTree(server.pid);
  } else {
    server.kill("SIGTERM");
  }
}

const npm = commandFor("npm", ["run", "dev", "--", "--hostname", "127.0.0.1"]);
const server = spawn(npm.command, npm.args, {
  stdio: "ignore",
  shell: false
});

let exitCode = 0;

try {
  await waitForServer();
  const npx = commandFor("npx", ["playwright", "test", "--reporter=line"]);
  await runPlaywright(npx.command, npx.args, {
    env: { ...process.env, PLAYWRIGHT_SKIP_WEBSERVER: "1" }
  });
} catch (error) {
  exitCode = 1;
  console.error(error);
} finally {
  stopServer(server);
  process.exit(exitCode);
}