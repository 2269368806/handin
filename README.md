# handin

一个文件夹，一句话，交得出去。

截图、微信传过来的文件、`课件 (1).pdf` 堆在一起时，把这个技能丢给你的 AI。它先给你一份能交的清单：哪份直接交，哪份是截图，哪份是副本不要交两份。你点头之前，不改任何文件。

## 装上

Claude Code、Cursor、Codex 这类能读 Agent Skills 的工具：

```text
把 handin 文件夹放进技能目录，让 AI 读 SKILL.md
```

没有这些工具也可以直接跑：

```powershell
python scripts/handin.py "D:\本周要交的"
```

确认清单没问题，再说一声，或自己运行：

```powershell
python scripts/handin.py "D:\本周要交的" --apply
```

`--apply` 只做两件事：截图按日期收进 `截图\日期`，不冲突的 `课件 (1).pdf` 改回 `课件.pdf`。不删除，不覆盖，不上传。

## 它认什么

| 看到 | 怎么处理 |
| --- | --- |
| pdf、doc、ppt、xls、zip | 放进「可以直接交」 |
| 文件名像截图、微信图片、mmexport | 单独列出，点头后按日期收走 |
| `(1)`、`- 副本` | 标出来。已有同名就不改 |
| exe、msi | 标明不用交 |

普通照片如果叫 `家庭聚餐.jpg`，不会被当成截图。

## 许可

MIT
