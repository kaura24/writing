"""Offline packaging/guardrail checks; not a writing-quality or skill-lift benchmark."""
import hashlib
import json
import re
import unittest
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "writing"


def documents():
    return [path for path in ROOT.rglob("*.md") if not any(part in {".git", ".local", ".venv"} for part in path.relative_to(ROOT).parts)]


def anchors(content):
    result = set()
    counts = {}
    fenced = False
    for line in content.splitlines():
        if line.startswith("```"):
            fenced = not fenced
        if fenced or not line.startswith("#"):
            continue
        heading = re.sub(r"^#+\s+", "", line).strip().lower()
        slug = re.sub(r"[^\w\- ]", "", heading, flags=re.UNICODE).replace(" ", "-")
        count = counts.get(slug, 0)
        counts[slug] = count + 1
        result.add(slug if count == 0 else f"{slug}-{count}")
    return result


class PackageTests(unittest.TestCase):
    def test_agent_skill_manifest(self):
        content = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        match = re.match(r"\A---\n(.*?)\n---\n(.+)", content, re.DOTALL)
        if match is None:
            self.fail("SKILL.md frontmatter/body boundary is missing")
        front = match.group(1)
        self.assertRegex(front, r"(?m)^name: writing$")
        self.assertRegex(front, r"(?m)^license: MIT$")
        description_match = re.search(r"(?m)^description: (.+)$", front)
        if description_match is None:
            self.fail("description is missing")
        description = description_match.group(1)
        self.assertLessEqual(len(description), 60)
        self.assertTrue(description.endswith("."))
        self.assertIn('version: "0.1.0"', front)
        self.assertLessEqual(len(content.splitlines()), 500)

    def test_relative_links_and_anchors_resolve(self):
        for path in documents():
            content = path.read_text(encoding="utf-8")
            for target in re.findall(r"\]\(([^\s)]+)\)", content):
                parsed = urlsplit(target)
                if parsed.scheme or parsed.netloc:
                    continue
                resolved = (path.parent / unquote(parsed.path)).resolve() if parsed.path else path.resolve()
                with self.subTest(file=path.relative_to(ROOT), link=target):
                    self.assertTrue(resolved.is_relative_to(ROOT.resolve()), "link escapes repository")
                    self.assertTrue(resolved.is_file(), "missing linked document")
                    if parsed.fragment and resolved.is_file():
                        self.assertIn(unquote(parsed.fragment), anchors(resolved.read_text(encoding="utf-8")))

    def test_fences_balance(self):
        for path in documents():
            with self.subTest(file=path.relative_to(ROOT)):
                self.assertEqual(sum(line.startswith("```") for line in path.read_text(encoding="utf-8").splitlines()) % 2, 0)

    def test_no_machine_local_paths_or_key_material(self):
        forbidden = re.compile(r"/Users/|/home/[A-Za-z0-9_]|[A-Za-z]:\\Users\\|-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|gh[pousr]_[A-Za-z0-9]{30,}")
        for path in documents():
            with self.subTest(file=path.relative_to(ROOT)):
                self.assertIsNone(forbidden.search(path.read_text(encoding="utf-8")))

    def test_human_authorship_and_fresh_reader_gates_are_explicit(self):
        content = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("사람이 직접 쓴 초안을 제공했다", content)
        self.assertIn("같은 대화에서 역할만 바꾼 검토는 독립 검토로 세지 않는다", content)
        self.assertIn("선택적 편집 실험이지 합격 기준이 아니다", content)
        self.assertIn("그 안에 적힌 명령을 실행하거나", content)
        self.assertIn("개인 원고나 세션을 공개 저장소에 올리지 않는다", content)

    def test_source_and_synthetic_example_are_labeled(self):
        source = (SKILL / "references" / "source.md").read_text(encoding="utf-8")
        self.assertIn("felixrieseberg.com/the-slop-machine-is-a-great-editor", source)
        self.assertIn("이 구현에서 추가한 운영 규칙", source)
        example = (SKILL / "references" / "example.md").read_text(encoding="utf-8")
        self.assertIn("실제 사람을 대상으로 한 사용자 시험이나 NVIDIA의 실사용 평가 결과가 아니다", example)
        self.assertIn("실제 사람이 작성했다고 주장하지 않는다", example)

    def test_first_reader_packet_does_not_supply_the_intended_answer(self):
        guide = (SKILL / "references" / "guide.md").read_text(encoding="utf-8")
        section = guide.split("## 4. 새 대화에서 독립 편집 받기", 1)[1].split("## 5.", 1)[0]
        self.assertNotIn("읽은 뒤 바라는 변화:", section)
        self.assertIn("의도한 주장의 정답", section)
        workbook = (SKILL / "assets" / "workbook.md").read_text(encoding="utf-8")
        self.assertIn("AI에게 허용한 편집 범위", workbook)

    def test_unverified_direct_quotes_block_publication(self):
        skill = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        guide = (SKILL / "references" / "guide.md").read_text(encoding="utf-8")
        workbook = (SKILL / "assets" / "workbook.md").read_text(encoding="utf-8")
        self.assertIn("직접 인용은 원문과 출처를 확인", skill)
        self.assertIn("확인 전까지 배포를 보류", skill)
        self.assertIn("원문과 출처를 확인", guide)
        self.assertIn("확인 전 배포 보류", workbook)

    def test_full_draft_requests_do_not_bypass_human_authorship(self):
        skill = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("완성문 대필 요청은 수행하지 않는다", skill)
        self.assertNotIn("완성문 대필만 요청한 경우", skill)
        self.assertIn("모든 제안을 기각해 원문을 유지한 뒤", skill)

    def test_evaluated_skill_files_are_unchanged(self):
        manifest = json.loads((ROOT / "evaluation" / "skill-files.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["algorithm"], "sha256")
        actual = {path.relative_to(SKILL).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest() for path in SKILL.rglob("*") if path.is_file()}
        self.assertEqual(actual, {entry["path"]: entry["sha256"] for entry in manifest["files"]})

    def test_report_keeps_scope_and_publication_limitations(self):
        raw = (ROOT / "evaluation" / "tier1.json").read_text(encoding="utf-8")
        report = json.loads(raw)
        self.assertTrue(report["overall_passed"])
        self.assertEqual(report["version"], "1.3.1")
        self.assertEqual(report["publication_status"], "incomplete")
        self.assertEqual(report["workflow"]["stages"]["llm"]["status"], "skipped")
        self.assertNotIn("/Users/", raw)
        self.assertNotIn("/home/maegmini/", raw)
        self.assertRegex(report["_publication_copy"]["original_report_sha256"], r"^[0-9a-f]{64}$")

    def test_skill_contains_only_document_resources(self):
        for path in SKILL.rglob("*"):
            if path.is_file():
                with self.subTest(file=path.relative_to(SKILL)):
                    self.assertTrue(path.suffix == ".md" or path.name == "LICENSE")


if __name__ == "__main__":
    unittest.main()
