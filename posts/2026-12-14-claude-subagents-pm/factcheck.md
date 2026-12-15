# 팩트체크 — `2026-12-14-claude-subagents-pm`

- 확인일: 2026-12-14
- 기준 1차 출처(A등급): Anthropic 공식 문서 `Create custom subagents` (`https://code.claude.com/docs/en/sub-agents`, `sub-agents.md` 직접 확인, HTTP 200)

| 항목 | 원고 표현 | 출처(URL·날짜) | 판정 | 메모 |
|---|---|---|---|---|
| 독립 컨텍스트 창 | 자기만의 독립 컨텍스트 창에서 일하고 핵심 요약만 메인 대화로 돌려보냄 | https://code.claude.com/docs/en/sub-agents (2026-12-14 확인): "Each subagent runs in its own context window... returns only the summary" | 일치 | 정확 |
| 저장 위치 및 우선순위 | 프로젝트 `.claude/agents/` (우선순위 3), 개인 `~/.claude/agents/` (우선순위 4), 재귀 스캔 | https://code.claude.com/docs/en/sub-agents (2026-12-14 확인): Scope 표 Priority 3(`.claude/agents/`), Priority 4(`~/.claude/agents/`) | 일치 | Managed(1) > `--agents`(2) > `.claude/agents/`(3) > `~/.claude/agents/`(4) > Plugin(5) |
| YAML Frontmatter 필드 | `name`, `description`, `tools`, `model` (`haiku`·`sonnet`·`opus`·`inherit`) | https://code.claude.com/docs/en/sub-agents (2026-12-14 확인): Quickstart 및 Frontmatter reference | 일치 | `tools: Read, Grep, Glob` 읽기 전용 제한 확인 |
| description 토큰 경고 한도 | 사용자 정의 description 합계 15,000토큰 초과 시 시작 경고 | https://code.claude.com/docs/en/sub-agents (2026-12-14 확인): "exceed 15,000 tokens, Claude Code shows a warning at startup" | 일치 | 정확 |
| 기본 내장 서브에이전트 | `Explore`, `Plan`, `General-purpose` 기본 내장; Explore/Plan은 `Edit, Write, NotebookEdit` 제외 | https://code.claude.com/docs/en/sub-agents (2026-12-14 확인): Built-in subagents 탭 | 일치 | 정확 |
| 사용 한도 공유 | 서브에이전트 요청도 메인 대화와 같은 Claude 사용 한도를 함께 사용 | https://code.claude.com/docs/en/sub-agents (2026-12-14 확인): "count toward the same usage limits as your main conversation" | 일치 | 과장 방지 핵심 현실 체크 |
| 이름 중복 점검 | 같은 폴더(하위 폴더 포함) 내 `name` 중복 시 1개만 로드, `/doctor`로 점검 가능 | https://code.claude.com/docs/en/sub-agents (2026-12-14 확인): Choose the subagent scope Note | 일치 | 정확 |

- 최종 판정: **전 항목 일치 (출처 없음 0건)**
