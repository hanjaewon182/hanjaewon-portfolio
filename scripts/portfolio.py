"""포트폴리오 자동 업데이트 스크립트

사용법
  python scripts/portfolio.py from-issue   # 이슈 양식(ISSUE_BODY 환경 변수)으로 새 프로젝트 폴더 만들기
  python scripts/portfolio.py build        # 모든 프로젝트 폴더를 읽어 projects.json, README.md 카드 다시 만들기

프로젝트 폴더 규칙
  <폴더>/project.json  카드와 상세 페이지 위쪽에 보이는 정보
  <폴더>/README.md     상세 설명 (첫 번째 '---' 아래부터 웹사이트에 표시)
  이름이 '_' 나 '.' 으로 시작하는 폴더는 무시합니다 (_template 등).
"""
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
START = "<!-- PROJECTS:START -->"
END = "<!-- PROJECTS:END -->"
NO_RESPONSE = "_No response_"

# 이슈 양식의 라벨 → 내부 키 (ISSUE_TEMPLATE/add-project.yml 의 label 과 같아야 함)
FIELDS = {
    "폴더 이름 (영어)": "id",
    "프로젝트 이름": "title",
    "이모지": "emoji",
    "구분": "kind",
    "한 줄 설명 (카드에 표시)": "summary",
    "부제목 (상세 페이지 맨 위)": "tagline",
    "기간": "period",
    "팀 구성": "team",
    "내 역할": "role",
    "사용 기술 (쉼표로 구분)": "tech",
    "팀원 (선택)": "members",
    "링크 (선택)": "links",
    "1. 프로젝트 소개": "s1",
    "2. 실행 방법": "s2",
    "3. 내가 한 부분 중 중요하게 생각한 부분": "s3",
    "4. 느낀 점 및 향후 수정할 부분": "s4",
    "5. 기타": "s5",
}
SECTIONS = [
    ("s1", "1. 프로젝트 소개"),
    ("s2", "2. 실행 방법"),
    ("s3", "3. 내가 한 부분 중 중요하게 생각한 부분"),
    ("s4", "4. 느낀 점 및 향후 수정할 부분"),
    ("s5", "5. 기타"),
]


def fail(msg):
    print(f"::error::{msg}")
    out = os.environ.get("GITHUB_OUTPUT")
    if out:
        with open(out, "a", encoding="utf-8") as f:
            f.write(f"error={msg}\n")
    sys.exit(1)


def set_output(key, value):
    out = os.environ.get("GITHUB_OUTPUT")
    if out:
        with open(out, "a", encoding="utf-8") as f:
            f.write(f"{key}={value}\n")


# ---------------------------------------------------------------- 이슈 양식 읽기
def parse_issue(body):
    """GitHub 이슈 양식 본문('### 라벨' + 값)을 dict 로 바꾼다."""
    data, key, buf = {}, None, []
    for line in body.replace("\r\n", "\n").split("\n"):
        m = re.match(r"^###\s+(.+?)\s*$", line)
        if m and m.group(1) in FIELDS:
            if key:
                data[key] = "\n".join(buf).strip()
            key, buf = FIELDS[m.group(1)], []
        elif key:
            buf.append(line)
    if key:
        data[key] = "\n".join(buf).strip()
    return {k: ("" if v == NO_RESPONSE else v) for k, v in data.items()}


def slugify(s):
    s = re.sub(r"[^a-z0-9-]+", "-", s.strip().lower())
    return re.sub(r"-{2,}", "-", s).strip("-")


def parse_rows(text, n):
    """'a | b | c' 형식의 여러 줄을 칸 리스트로."""
    rows = []
    for line in text.splitlines():
        line = line.strip().lstrip("-").strip()
        if not line:
            continue
        cells = [c.strip() for c in line.split("|")]
        rows.append((cells + [""] * n)[:n])
    return rows


def from_issue():
    body = os.environ.get("ISSUE_BODY", "")
    d = parse_issue(body)
    if not d.get("title"):
        fail("프로젝트 이름이 비어 있어요.")
    pid = slugify(d.get("id", "")) or slugify(d["title"])
    if not pid:
        fail("폴더 이름은 영어 소문자, 숫자, - 로만 적어 주세요. (예: my-project)")
    folder = ROOT / pid
    if folder.exists():
        fail(f"'{pid}' 폴더가 이미 있어요. 다른 폴더 이름을 적어 주세요.")

    existing = load_projects()
    meta = {
        "title": d["title"],
        "emoji": d.get("emoji") or "📁",
        "kind": d.get("kind") or "개인 프로젝트",
        "summary": d.get("summary", ""),
        "tagline": d.get("tagline") or d.get("summary", ""),
        "period": d.get("period", ""),
        "team": d.get("team") or "개인",
        "role": d.get("role", ""),
        "tech": [t.strip() for t in re.split(r"[,，、\n]", d.get("tech", "")) if t.strip()],
        "order": max([p.get("order", 0) for p in existing] + [0]) + 1,
    }
    members = []
    for part, name, task, me in parse_rows(d.get("members", ""), 4):
        if part or name:
            m = {"part": part, "name": name, "task": task}
            if me.lower() in ("나", "me", "o", "y", "yes", "본인"):
                m["me"] = True
            members.append(m)
    if members:
        meta["members"] = members
    links = [{"label": a, "href": b} for a, b in parse_rows(d.get("links", ""), 2) if a and b.startswith("http")]
    if links:
        meta["links"] = links

    # README.md
    lines = [f"# {meta['emoji']} {meta['title']}", ""]
    if meta["tagline"]:
        lines += [f"> {meta['tagline']}", ""]
    for label, key in [("구분", "kind"), ("기간", "period"), ("팀", "team"), ("내 역할", "role")]:
        if meta.get(key):
            lines.append(f"- **{label}**: {meta[key]}")
    if meta["tech"]:
        lines.append(f"- **사용 기술**: {', '.join(meta['tech'])}")
    for l in links:
        lines.append(f"- **{l['label']}**: {l['href']}")
    if members:
        lines += ["", "| 파트 | 담당 | 맡은 일 |", "|------|------|--------|"]
        for m in members:
            name = f"**{m['name']} (본인)**" if m.get("me") else m["name"]
            lines.append(f"| {m['part']} | {name} | {m['task']} |")
    for key, heading in SECTIONS:
        text = d.get(key, "").strip()
        if text:
            lines += ["", "---", "", f"## {heading}", "", text]
    lines.append("")

    folder.mkdir()
    (folder / "README.md").write_text("\n".join(lines), encoding="utf-8")
    (folder / "project.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    set_output("id", pid)
    set_output("title", meta["title"])
    print(f"만든 폴더: {pid}")


# ---------------------------------------------------------------- 목록 만들기
def load_projects():
    out = []
    for p in sorted(ROOT.iterdir()):
        if not p.is_dir() or p.name.startswith((".", "_")) or p.name == "scripts":
            continue
        f = p / "project.json"
        if not f.exists():
            continue
        try:
            meta = json.loads(f.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            print(f"::warning::{f} 를 읽지 못했어요: {e}")
            continue
        if meta.get("hidden"):
            continue
        meta["id"] = p.name
        out.append(meta)
    out.sort(key=lambda m: (m.get("order", 999), m.get("title", "")))
    return out


def card(m):
    tech = " · ".join(m.get("tech", []))
    return f"""<td width="50%" valign="top">

### [{m.get('emoji', '📁')} {m['title']}](./{m['id']})
`{m.get('kind', '')}`

{m.get('summary', '')}

**팀** {m.get('team', '')}<br>
**역할** {m.get('role', '')}<br>
**기술** {tech}

</td>"""


def build():
    projects = load_projects()
    keys = ["id", "title", "emoji", "kind", "summary", "tagline", "period", "team", "role", "tech", "links", "members"]
    slim = [{k: m[k] for k in keys if k in m} for m in projects]
    (ROOT / "projects.json").write_text(json.dumps(slim, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    rows = []
    for i in range(0, len(projects), 2):
        pair = projects[i:i + 2]
        cells = [card(m) for m in pair]
        if len(pair) == 1:
            cells.append('<td width="50%" valign="top"></td>')
        rows.append("<tr>\n" + "\n".join(cells) + "\n</tr>")
    table = "<table>\n" + "\n".join(rows) + "\n</table>" if rows else "_아직 프로젝트가 없어요._"

    readme = ROOT / "README.md"
    s = readme.read_text(encoding="utf-8")
    if START in s and END in s:
        a, b = s.index(START) + len(START), s.index(END)
        s = s[:a] + "\n" + table + "\n" + s[b:]
        readme.write_text(s, encoding="utf-8")
    else:
        print("::warning::README.md 에 PROJECTS 표시가 없어 카드는 건너뜀")
    print(f"프로젝트 {len(projects)}개: " + ", ".join(m["id"] for m in projects))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "build"
    {"from-issue": from_issue, "build": build}[cmd]()
