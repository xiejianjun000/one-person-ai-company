# 一人公司数据闭环修复

> 2026-05-12 | Compound标准：每次任务后必写

## 解决了什么问题

Dashboard和CEO是两个完全隔离的数据孤岛——右侧栏显示的是静态模板，CEO实际记忆存在另一个目录，对话后被自动删除。

## 技术方案

### 5个断裂点 × 3个文件修复

| 断裂点 | 修复 |
|:---|:---|
| 右侧栏读假数据 | `memory/route.ts` MEMORY_DIR从`data/memory/`→`hermes-home/memories/` |
| CEO记忆被删除 | `ceo-chat/route.ts` rm -rf 只清sessions/cache，保留memories |
| SOUL.md不生效 | `ceo-chat/route.ts` system prompt从hermes-home/SOUL.md读取 |
| 调度引擎未接入 | `ceo-chat/route.ts` 顶部静态import team-scheduler |
| Agent路径读不到 | `team-scheduler.ts` 从team profile直接构建prompt，不读磁盘 |

### 性能修复

最初用了`await import("@/data/team-profiles.json")`动态加载57KB JSON，导致Next.js dev模式每次请求重新解析，内存飙到6.5GB。改为顶部静态import后降到246MB。

## 遇到的坑

1. **动态import在Next.js API route中的代价** — 每次请求都触发webpack重新解析，dev模式下尤其致命
2. **Hermes框架的HERMES_SYSTEM覆盖SOUL.md** — hermes_stream.py的`system_message`参数会覆盖框架自动加载的SOUL.md，需要用环境变量传入完整system prompt
3. **TypeScript import路径** — `@/data/team-profiles.json` 必须放在`src/data/`下（`@/`指向`src/`）

## 关键代码片段

```typescript
// ceo-chat/route.ts: system prompt从SOUL.md读取
let soulContent = ""
try {
  const soulPath = path.join(HERMES_HOME, "SOUL.md")
  if (fs.existsSync(soulPath)) soulContent = fs.readFileSync(soulPath, "utf-8").trim()
} catch {}
const identity = soulContent
  ? `${soulContent}\n\n当前公司：${companyName} | CEO：${ceoName}`
  : `你是 ${ceoName}，${companyName} 的 CEO...`
```

```typescript
// ceo-chat/route.ts: 保留memories
const cleanupPaths = [
  path.resolve(HERMES_HOME, "sessions/*"),
  path.resolve(HERMES_HOME, "cache/*"),
  path.resolve(HERMES_HOME, ".skills_prompt_snapshot.json"),
  path.resolve(HERMES_HOME, "models_dev_cache.json"),
].join(" ")
execSync("rm -rf " + cleanupPaths, { timeout: 3000 })
```
