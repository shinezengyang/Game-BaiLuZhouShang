#!/usr/bin/env node

const fs = require("fs");

function readJson(file) {
  return JSON.parse(fs.readFileSync(file, "utf8"));
}

function writeJson(file, value) {
  fs.writeFileSync(file, JSON.stringify(value, null, 2) + "\n");
}

function upsertAgent(agents, nextAgent) {
  const idx = agents.findIndex((agent) => agent.id === nextAgent.id);
  if (idx >= 0) {
    agents[idx] = { ...agents[idx], ...nextAgent };
    return agents;
  }
  return [...agents, nextAgent];
}

function main() {
  const [mainPath, secondaryPath, outputPath] = process.argv.slice(2);
  if (!mainPath || !secondaryPath || !outputPath) {
    console.error("Usage: merge-openclaw-config.js <main.json> <secondary.json> <output.json>");
    process.exit(1);
  }

  const mainConfig = readJson(mainPath);
  const secondaryConfig = readJson(secondaryPath);

  const mainFeishu = mainConfig.channels?.feishu || {};
  const secondaryFeishu = secondaryConfig.channels?.feishu || {};
  const mainReceiver = mainConfig.env?.vars?.FEISHU_RECEIVER;
  const secondaryReceiver = secondaryConfig.env?.vars?.FEISHU_RECEIVER;

  mainConfig.agents = mainConfig.agents || {};
  mainConfig.agents.list = upsertAgent(mainConfig.agents.list || [], {
    id: "main",
    workspace: "~/.openclaw/workspace",
    agentDir: "~/.openclaw/agents/main/agent",
  });
  mainConfig.agents.list = upsertAgent(mainConfig.agents.list, {
    id: "gpt",
    default: false,
    name: "Chat (OpenAI Codex)",
    workspace: "~/.openclaw/workspace-gpt",
    agentDir: "~/.openclaw/agents/gpt/agent",
    model: {
      primary: "openai-codex/gpt-5.4",
      fallbacks: [],
    },
  });

  mainConfig.bindings = [
    {
      agentId: "main",
      match: {
        channel: "feishu",
        accountId: "default",
        ...(mainReceiver ? { peer: { kind: "direct", id: mainReceiver } } : {}),
      },
    },
    {
      agentId: "main",
      match: { channel: "feishu", accountId: "default" },
    },
    {
      agentId: "gpt",
      match: {
        channel: "feishu",
        accountId: "gptbot",
        ...(secondaryReceiver ? { peer: { kind: "direct", id: secondaryReceiver } } : {}),
      },
    },
    {
      agentId: "gpt",
      match: { channel: "feishu", accountId: "gptbot" },
    },
  ];

  mainConfig.channels = mainConfig.channels || {};
  mainConfig.channels.feishu = {
    ...mainFeishu,
    enabled: true,
    connectionMode: mainFeishu.connectionMode || secondaryFeishu.connectionMode || "websocket",
    domain: mainFeishu.domain || secondaryFeishu.domain || "feishu",
    groupPolicy: mainFeishu.groupPolicy || secondaryFeishu.groupPolicy || "open",
    defaultAccount: "default",
    accounts: {
      default: {
        appId: mainFeishu.appId || mainConfig.env?.vars?.FEISHU_APP_ID,
        appSecret: mainFeishu.appSecret || mainConfig.env?.vars?.FEISHU_APP_SECRET,
        botName: "Main Feishu Bot",
      },
      gptbot: {
        appId: secondaryFeishu.appId || secondaryConfig.env?.vars?.FEISHU_APP_ID,
        appSecret: secondaryFeishu.appSecret || secondaryConfig.env?.vars?.FEISHU_APP_SECRET,
        botName: "GPT Feishu Bot",
      },
    },
  };

  delete mainConfig.channels.feishu.appId;
  delete mainConfig.channels.feishu.appSecret;

  writeJson(outputPath, mainConfig);
  console.log(outputPath);
}

main();
