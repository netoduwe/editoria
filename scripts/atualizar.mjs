#!/usr/bin/env node
// Confere e aplica novas versões do kit sem tocar nos vídeos, projetos e marca do aluno.
// Uso: node scripts/atualizar.mjs checar   → avisa se há versão nova (silencioso sem internet)
//      node scripts/atualizar.mjs          → atualiza (com Git: pull; sem Git: baixa o ZIP)
import { spawnSync } from "node:child_process";
import { cpSync, existsSync, mkdirSync, mkdtempSync, readFileSync, readdirSync, rmSync, statSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join, relative } from "node:path";
import { fileURLToPath } from "node:url";

const RAIZ = join(dirname(fileURLToPath(import.meta.url)), "..");
const RAW = "https://raw.githubusercontent.com/netoduwe/editoria/main/";
const ZIP = "https://github.com/netoduwe/editoria/archive/refs/heads/main.zip";
// pastas do aluno: nunca sobrescritas na atualização sem Git
const DO_ALUNO = ["entrada", "saida", "projetos", "referencias", "marca", "marcas", "biblioteca/local", ".git"];

const ler = (f) => (existsSync(f) ? readFileSync(f, "utf8").trim() : "0.0.0");
const num = (v) => v.split(".").map((n) => parseInt(n, 10) || 0);
const maior = (a, b) => { const [x, y] = [num(a), num(b)]; for (let i = 0; i < 3; i++) if (x[i] !== y[i]) return x[i] > y[i]; return false; };
const git = (...a) => spawnSync("git", ["-c", "user.name=Aluno", "-c", "user.email=aluno@editor-ia.local", ...a], { cwd: RAIZ, encoding: "utf8" });

async function remota() {
  try {
    const r = await fetch(RAW + "VERSION", { signal: AbortSignal.timeout(5000) });
    return r.ok ? (await r.text()).trim() : null;
  } catch { return null; }
}

// trechos do CHANGELOG remoto mais novos que a versão local
async function novidades(local) {
  try {
    const txt = await (await fetch(RAW + "CHANGELOG.md", { signal: AbortSignal.timeout(5000) })).text();
    return txt.split(/^## /m).slice(1).filter((s) => maior(s.split(/\s/)[0], local)).map((s) => "## " + s.trim()).join("\n\n");
  } catch { return ""; }
}

const local = ler(join(RAIZ, "VERSION"));
const nova = await remota();

if (process.argv[2] === "checar") {
  if (nova && maior(nova, local)) {
    console.log(`NOVA VERSÃO: ${local} → ${nova}\n\n${await novidades(local)}`);
  } else console.log(nova ? `Kit em dia (${local}).` : `Sem conexão para checar (versão local ${local}).`);
  process.exit(0);
}

if (!nova) { console.error("✗ Não consegui acessar o GitHub. Confira a internet e tente de novo."); process.exit(1); }
if (!maior(nova, local)) { console.log(`Kit já está na versão mais nova (${local}).`); process.exit(0); }

if (existsSync(join(RAIZ, ".git"))) {
  // guarda as alterações do aluno num commit local antes de puxar
  if (git("status", "--porcelain").stdout.trim()) git("add", "-A"), git("commit", "-q", "-m", "Minhas alterações antes de atualizar");
  const pull = git("pull", "--no-rebase", "--no-edit", "-X", "ours", "https://github.com/netoduwe/editoria.git", "main");
  if (pull.status !== 0) {
    // conflitos que o -X ours não resolve (ex.: arquivo apagado no kit e alterado no aluno)
    const presos = git("diff", "--name-only", "--diff-filter=U").stdout.split("\n").filter(Boolean);
    for (const f of presos) {
      if (f.includes("__pycache__")) git("rm", "-q", "--", f);
      else git("checkout", "--ours", "--", f).status === 0 ? git("add", "--", f) : git("rm", "-q", "--", f);
    }
    if (git("commit", "-q", "--no-edit").status !== 0 && git("diff", "--name-only", "--diff-filter=U").stdout.trim()) {
      git("merge", "--abort");
      console.error(`✗ Atualização cancelada, nada mudou.\n${pull.stderr}`);
      process.exit(1);
    }
  }
} else {
  // sem Git: baixa o ZIP e copia por cima, guardando backup de tudo que for substituído
  const tmp = mkdtempSync(join(tmpdir(), "editoria-"));
  const zip = join(tmp, "kit.zip");
  const r = await fetch(ZIP);
  if (!r.ok) { console.error("✗ Falha ao baixar o kit."); process.exit(1); }
  writeFileSync(zip, Buffer.from(await r.arrayBuffer()));
  const tar = spawnSync("tar", ["-xf", zip, "-C", tmp]);
  if (tar.status !== 0 && spawnSync("unzip", ["-q", zip, "-d", tmp]).status !== 0) { console.error("✗ Não consegui extrair o ZIP."); process.exit(1); }
  const origem = join(tmp, "editoria-main");
  const backup = join(RAIZ, ".backup-atualizacao", `${local}-para-${nova}`);
  const copiar = (dir) => {
    for (const nome of readdirSync(dir)) {
      const de = join(dir, nome), rel = relative(origem, de).replaceAll("\\", "/"), para = join(RAIZ, rel);
      if (statSync(de).isDirectory()) { copiar(de); continue; }
      const doAluno = DO_ALUNO.some((p) => rel === p || rel.startsWith(p + "/"));
      if (existsSync(para)) {
        if (doAluno || readFileSync(para).equals(readFileSync(de))) continue;
        mkdirSync(dirname(join(backup, rel)), { recursive: true });
        cpSync(para, join(backup, rel));
      }
      mkdirSync(dirname(para), { recursive: true });
      cpSync(de, para);
    }
  };
  copiar(origem);
  rmSync(tmp, { recursive: true, force: true });
  if (existsSync(backup)) console.log(`Arquivos substituídos guardados em ${relative(RAIZ, backup)}`);
}

const agora = ler(join(RAIZ, "VERSION"));
if (agora !== nova) { console.error(`✗ A atualização não terminou (versão local ${agora}, nova ${nova}).`); process.exit(1); }
console.log(`✓ Kit atualizado: ${local} → ${agora}\n\n${await novidades(local)}`);
