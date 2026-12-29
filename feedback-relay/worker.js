/**
 * 물류·관세 계산기 의견개진 중계 서버 (Cloudflare Worker)
 *
 * 흐름: 계산기 화면 → (이 Worker: 봇 차단 · 횟수 제한 · 내용 필터)
 *       → 비공개 접수함 저장소에 `검토전` 이슈 생성 (운영자가 읽고 보류하면 `검토대기`)
 *       → 운영자가 `승인` 라벨을 달면 접수함의 GitHub Action이 공개 저장소에 이슈로 옮겨 게시
 *       → `비채택` 라벨이면 비채택 댓글을 달고 닫는다 (비공개 접수함에만 남음)
 *       → 필터에 걸린 글도 접수함에 `비채택` 상태(닫힘)로 기록만 하고 공개하지 않는다
 *
 * GitHub 토큰은 이 Worker의 비밀 변수(secret)에만 둔다. 화면 코드에는 절대 넣지 않는다.
 *
 * 환경 변수 (wrangler.toml [vars] 또는 대시보드)
 *   INBOX_REPO        접수함 저장소 "owner/name" (비공개)
 *   ALLOWED_ORIGINS   허용 출처, 쉼표 구분 (예: https://yeoni-sh.github.io)
 *   BLOCK_WORDS       추가 차단어, 쉼표 구분 (선택)
 * 비밀 변수 (wrangler secret put)
 *   GITHUB_TOKEN      접수함 저장소 Issues: Read and write 만 가진 fine-grained 토큰
 *   TURNSTILE_SECRET  Cloudflare Turnstile 비밀 키
 * 바인딩 (선택)
 *   FEEDBACK_LIMITER  Workers Rate Limiting 바인딩 (IP당 분당 횟수 제한)
 */

const MIN_LEN = 10;
const MAX_LEN = 2000;
const MAX_LINKS = 2;

const TYPES = { feature: '기능제안', bug: '버그', data: '데이터요청', other: '기타' };
const TYPE_KO = { feature: '기능 제안', bug: '오류·버그 제보', data: 'HS·운임·FTA 데이터 요청', other: '기타' };
const TABS = {
  common: '공통', pallet: '1. 팔렛트', container: '2. 컨테이너', truck: '3. 화물차', freight: '4. 안전운임',
  surcharge: '5. D&D', vgm: '6. VGM', fta: '7. 원산지결정', customs: '8. 세관장확인', lcl: '9. AIR vs LCL', cost: '수입원가', export: '수출원가',
};

// 기본 차단어: 오탐을 줄이려고 업무 문맥에 나오지 않는 전형적 스팸 표현만 둔다.
// (어차피 사람 승인 단계가 있으므로, 애매한 단어는 BLOCK_WORDS로 운영하면서 추가)
const DEFAULT_BLOCK = [
  '카지노', '바카라', '슬롯사이트', '먹튀', '토토사이트', '비아그라', '시알리스', '야동', '출장안마', '리딩방',
  'casino', 'viagra', 'cialis', 'porn', 'escort',
];

function json(body, status, origin) {
  // 204(사전 요청 응답)는 본문을 가질 수 없다
  return new Response(status === 204 ? null : JSON.stringify(body), {
    status,
    headers: {
      'Content-Type': 'application/json; charset=utf-8',
      'Access-Control-Allow-Origin': origin || '',
      'Access-Control-Allow-Methods': 'POST, OPTIONS',
      'Access-Control-Allow-Headers': 'Content-Type',
      'Access-Control-Max-Age': '86400',
      Vary: 'Origin',
    },
  });
}

function allowedOrigin(req, env) {
  const origin = req.headers.get('Origin') || '';
  const list = String(env.ALLOWED_ORIGINS || '').split(',').map(s => s.trim()).filter(Boolean);
  return list.indexOf(origin) >= 0 ? origin : '';
}

function countLinks(s) {
  const m = s.match(/(https?:\/\/|www\.)/gi);
  return m ? m.length : 0;
}

/** 내용 필터. 통과하면 '' , 걸리면 사유 코드 */
export function filterMessage(msg, env) {
  const text = String(msg || '').trim();
  if (text.length < MIN_LEN) return 'too_short';
  if (text.length > MAX_LEN) return 'too_long';
  if (/(.)\1{9,}/u.test(text)) return 'spam';              // 같은 글자 10번 이상 반복
  if (countLinks(text) > MAX_LINKS) return 'spam';          // 링크 3개 이상
  const lower = text.toLowerCase().replace(/\s+/g, '');
  const extra = String((env && env.BLOCK_WORDS) || '').split(',').map(s => s.trim()).filter(Boolean);
  for (const w of DEFAULT_BLOCK.concat(extra)) {
    if (lower.indexOf(w.toLowerCase().replace(/\s+/g, '')) >= 0) return 'blocked_word';
  }
  return '';
}

/** 이슈 본문에서 @멘션·이미지·HTML이 작동하지 않도록 무력화 */
function neutralize(s) {
  return String(s || '')
    .replace(/@/g, '＠')
    .replace(/~~~/g, '～～～')
    .replace(/[\u0000-\u0008\u000B\u000C\u000E-\u001F]/g, '');
}

function firstLine(s, max) {
  let line = String(s || '').split(/\r?\n/)[0].trim();
  if (line.length > max) line = line.slice(0, max - 1).trim() + '…';
  return line;
}

async function verifyTurnstile(token, ip, env) {
  if (!env.TURNSTILE_SECRET) return true; // 키 미설정 시 검사 생략 (설치 직후 시험용)
  if (!token) return false;
  const form = new FormData();
  form.append('secret', env.TURNSTILE_SECRET);
  form.append('response', token);
  if (ip) form.append('remoteip', ip);
  const r = await fetch('https://challenges.cloudflare.com/turnstile/v0/siteverify', { method: 'POST', body: form });
  const data = await r.json().catch(() => ({}));
  return !!data.success;
}

const FILTER_REASON = { spam: '반복 문자 또는 링크 과다', blocked_word: '차단어 포함' };

async function gh(env, method, path, payload) {
  const r = await fetch('https://api.github.com' + path, {
    method,
    headers: {
      Authorization: `Bearer ${env.GITHUB_TOKEN}`,
      Accept: 'application/vnd.github+json',
      'X-GitHub-Api-Version': '2022-11-28',
      'User-Agent': 'logistics-calc-feedback-relay',
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(payload),
  });
  if (!r.ok) {
    console.error('github', method, path, r.status, await r.text().catch(() => ''));
    return null;
  }
  return r.json().catch(() => ({}));
}

export default {
  async fetch(req, env) {
    const origin = allowedOrigin(req, env);
    if (req.method === 'OPTIONS') return json({}, origin ? 204 : 403, origin);
    if (req.method !== 'POST') return json({ ok: false, error: 'method' }, 405, origin);
    if (!origin) return json({ ok: false, error: 'origin' }, 403, origin);

    const ip = req.headers.get('CF-Connecting-IP') || '';
    if (env.FEEDBACK_LIMITER) {
      const { success } = await env.FEEDBACK_LIMITER.limit({ key: ip || 'anon' });
      if (!success) return json({ ok: false, error: 'rate' }, 429, origin);
    }

    let data;
    try { data = await req.json(); } catch (e) { return json({ ok: false, error: 'bad_json' }, 400, origin); }

    // 허니팟: 사람에게는 보이지 않는 칸이 채워져 있으면 봇. 성공처럼 응답하고 버린다.
    if (data.website) return json({ ok: true }, 200, origin);

    if (!(await verifyTurnstile(data.turnstileToken, ip, env))) return json({ ok: false, error: 'bot' }, 403, origin);

    const type = TYPES[data.type] ? data.type : 'other';
    const tab = TABS[data.tab] ? data.tab : 'common';
    const msg = String(data.msg || '').trim();
    const reason = filterMessage(msg, env);

    const version = neutralize(String(data.version || '').slice(0, 20));
    const envText = neutralize(String(data.env || '').slice(0, 300));
    const title = neutralize(`[${TYPE_KO[type]}] ${TABS[tab]} — ${firstLine(msg, 60)}`);
    const body = [
      `**유형**: ${TYPE_KO[type]}`,
      `**관련 탭**: ${TABS[tab]}`,
      `**버전**: ${version || '-'}`,
      `**브라우저**: ${envText || '-'}`,
      '',
      '**의견 내용**',
      '~~~text',
      neutralize(msg),
      '~~~',
      '',
      '---',
      reason
        ? '_계산기 의견개진 코너 → 중계 서버 자동 필터에 걸려 비채택 처리됨._'
        : '_계산기 의견개진 코너 → 중계 서버 필터 통과. 읽은 뒤 판단을 보류하면 `검토대기`, 결정되면 `승인` 또는 `비채택` 라벨을 달아 주세요. 필요하면 제목·본문을 고친 뒤 승인해도 됩니다._',
    ].join('\n');

    // 짧은 글은 사용자가 고쳐 다시 보낼 수 있으므로 기록하지 않고 돌려보낸다.
    if (reason === 'too_short' || reason === 'too_long') return json({ ok: false, error: reason }, 422, origin);

    if (reason) {
      // 필터에 걸린 글: 접수함에 비채택으로 기록 → 사유 댓글 → 닫기. 공개되지 않는다.
      const issue = await gh(env, 'POST', `/repos/${env.INBOX_REPO}/issues`,
        { title: '[필터] ' + title, body, labels: ['비채택', '자동필터', TYPES[type]] });
      if (issue) {
        await gh(env, 'POST', `/repos/${env.INBOX_REPO}/issues/${issue.number}/comments`,
          { body: `비채택 (자동 필터: ${FILTER_REASON[reason] || reason}). 공개 저장소에 게시하지 않습니다. 잘못 걸러진 글이면 \`비채택\`·\`자동필터\` 라벨을 지우고 다시 열어 \`승인\` 라벨을 달면 게시됩니다.` });
        await gh(env, 'PATCH', `/repos/${env.INBOX_REPO}/issues/${issue.number}`,
          { state: 'closed', state_reason: 'not_planned' });
      }
      return json({ ok: false, error: 'filtered' }, 422, origin);
    }

    const created = await gh(env, 'POST', `/repos/${env.INBOX_REPO}/issues`,
      { title, body, labels: ['검토전', TYPES[type]] });
    if (!created) return json({ ok: false, error: 'upstream' }, 502, origin);
    return json({ ok: true }, 200, origin);
  },
};
