# OpenClaw 多 Agent + 多飞书绑定

这个仓库当前没有现成的 OpenClaw 代码，所以这里提供的是一套可直接落地的配置模板和初始化脚本，用来实现：

- 一个 OpenClaw Gateway
- 多个彼此隔离的 agent
- 每个 agent 绑定一个独立的飞书机器人账号

## 我确认到的信息

小红书链接本身在网页端会强制跳到登录页，我没法在未登录状态下稳定拿到完整正文；但从 OpenClaw 官方文档可以确认，你要的能力是 OpenClaw 原生支持的，不需要魔改框架核心：

- `agents.list` 可以定义多个独立 agent
- `channels.feishu.accounts` 可以配置多个飞书账号
- `bindings` 可以把不同 `accountId` 路由到不同 `agentId`

如果你是想做“一个 OpenClaw，挂多个飞书 bot，每个 bot 背后是不同人格/不同工作区”的方案，这套配置就是正解。

## 推荐方案

每个 agent 拥有独立的三样东西：

- 独立 `workspace`
- 独立 `agentDir`
- 独立会话目录

每个飞书机器人使用一个单独的 `accountId`，然后通过绑定规则把它路由到唯一 agent。

最核心的关系是：

```text
feishu accountId -> binding -> agentId -> workspace + agentDir + sessions
```

## 配置文件

直接参考这个模板：

- [examples/openclaw.multi-agent.feishu.json5](D:\git repositories\good_project\examples\openclaw.multi-agent.feishu.json5)

你需要替换：

- `appId`
- `appSecret`
- `botName`
- 各 agent 的 `workspace` 路径

## 初始化 agent 工作区

脚本：

- [scripts/new-openclaw-agent.ps1](D:\git repositories\good_project\scripts\new-openclaw-agent.ps1)

示例：

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\new-openclaw-agent.ps1 -AgentId sales -AgentName "Sales Agent"
powershell -ExecutionPolicy Bypass -File .\scripts\new-openclaw-agent.ps1 -AgentId support -AgentName "Support Agent"
powershell -ExecutionPolicy Bypass -File .\scripts\new-openclaw-agent.ps1 -AgentId ops -AgentName "Ops Agent"
```

脚本会创建：

- `~/.openclaw/workspace-<agentId>`
- `~/.openclaw/agents/<agentId>/agent`
- `~/.openclaw/agents/<agentId>/sessions`

并生成最基础的：

- `SOUL.md`
- `AGENTS.md`
- `USER.md`

## 实际接入步骤

1. 在飞书开放平台为每个 agent 创建一个独立应用，拿到各自的 `App ID` 和 `App Secret`。
2. 用脚本创建每个 agent 的本地工作区。
3. 把模板中的飞书账号信息填进你的 `~/.openclaw/openclaw.json`。
4. 确认 `bindings` 使用的是 `accountId` 绑定，而不是把多个账号都落到默认 agent。
5. 重启并验证：

```bash
openclaw gateway restart
openclaw agents list --bindings
openclaw channels status --probe
```

## 两种常见路由方式

### 方式 1：一个 agent 对应一个飞书账号

这就是本仓库模板采用的方式，适合：

- 销售 bot
- 客服 bot
- 运维 bot

每个 bot 是一个独立飞书应用，各自服务不同入口。

### 方式 2：一个飞书账号下，再按人或群分流

如果你只有一个飞书 bot，也可以继续用 `peer` 路由，比如：

- 某个用户 `ou_xxx` 路由到 agent A
- 某个群 `oc_xxx` 路由到 agent B

这种方式适合“同一个 bot，内部再做精细分流”。

## 关键注意事项

- 不要让多个 agent 共用同一个 `agentDir`，否则认证和会话会串。
- `bindings` 里如果省略 `accountId`，它只会命中默认账号。
- `defaultAccount` 只影响未显式指定 `accountId` 的出站行为，不会替代绑定规则。
- 如果多个绑定都能命中，按配置顺序和匹配优先级决定路由，所以更具体的规则要写在前面。

## 官方依据

我参考的是 OpenClaw 官方文档：

- Multi-Agent Routing: https://docs.openclaw.ai/concepts/multi-agent
- Feishu: https://docs.openclaw.ai/channels/feishu
