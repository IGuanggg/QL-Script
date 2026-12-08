#!/usr/bin/env node
/**
 * 上游同步后的定制回填脚本
 * ------------------------------------------------------------
 * 上游：yang7758258/ohhh_QL-Script
 * 本仓库：IGuanggg/ohhh_QL-Script
 *
 * 作用：把上游脚本里内置的作者邀请/助力改成本人的，并把写死的
 * actId/p2pId 改成运行时取第一个账号的实时值（避免过期）。
 *
 * 设计原则：只改 shangou_daily.js 这一个有生效作者邀请的脚本；
 * 匹配不到目标代码时如实报错退出，不静默产出错误的文件。
 */

const fs = require('fs');
const path = require('path');

const MY_CODE = 'nMek69DEMfx';
const MY_SHARE_ID =
  'hAXbaUW6K1xfFtoGdW3hDmEjyluZNV6ae9Y8DSsVqk6lrgEF63eIN9xRuqPFdsx0ye5ahc4GXi/aJ/ClNRLic+956p7Bdy9SF9o3IBDSctPSSrVontpiopEWcwrGmxSGezFxx9AkO2EJo19id6/GcZ0yIY1tVLAoO7RmKIyI0ZqyjZJKBmc5nalUYQVqGJv+0p7+u4Dmy7bMLS6ddsthVxxdP1wZIn3pthlg56LNGEFvDtSt49Euhbj3TTPgWPpHGown/fjmy3OA1rE5OM9p32qFeDQgZG2Db1+mN544vrL6rdtgP2atOQuNsB9frS/xpjrN5TsYkBsvKw0Siq8WjY7gwMhawgS+Ua8kMa4fB5hNBgajap7lBuBNnx0xdy5klsTrZZEZupTFGRNMS0FBUMgjrrxF3W0S3F+RCcixv6FZDAlzl1GCQjQ214F59zRSYl7lU3rKH0DC1+aLgJK+zpc3NINQ6Ut4ANOBZcakLBt4j1pi474XMuvIaJJEoJ0OS7I6f/E7CtaI56ACrCYlykUCghxOJ4wwxeDtObk+dTj/UBld80G+ID46JAueRGSv';

const file = path.join(__dirname, '..', 'shangou_daily.js');
if (!fs.existsSync(file)) {
  console.error('[apply-custom] 找不到 shangou_daily.js，上游可能改了文件名');
  process.exit(1);
}

let src = fs.readFileSync(file, 'utf8');
const before = src;
const applied = [];

// 1) 助力码默认值
src = src.replace(
  /env\(\s*"SHANGOU_AUTHOR_CODE"\s*,\s*"[^"]*"\s*\)/,
  `env("SHANGOU_AUTHOR_CODE", "${MY_CODE}")`,
);
if (src !== before) applied.push('助力码默认值');

// 2) shareId 默认值（上游默认空串）
const beforeShare = src;
src = src.replace(
  /env\(\s*"SHANGOU_AUTHOR_SHARE_ID"\s*,\s*"[^"]*"\s*\)/,
  `env("SHANGOU_AUTHOR_SHARE_ID", "${MY_SHARE_ID}")`,
);
if (src !== beforeShare) applied.push('助力 shareId 默认值');

// 3) actId/p2pId 改为运行时实时值（上游写死的固定值会过期）
const upstreamAuthorBlock =
  `  } else if (CONFIG.author.shareId && CONFIG.author.actId && CONFIG.author.p2pId) {\n` +
  `    authorTarget = { alias: "作者", uid: null, shareId: CONFIG.author.shareId, actId: CONFIG.author.actId, p2pId: CONFIG.author.p2pId, author: true };\n` +
  `  }`;

const myAuthorBlock =
  `  } else if (CONFIG.author.shareId) {\n` +
  `    const liveActId = process.env.SHANGOU_AUTHOR_ACT_ID ? CONFIG.author.actId : (infos[0].actId || CONFIG.author.actId);\n` +
  `    const liveP2pId = process.env.SHANGOU_AUTHOR_P2P_ID ? CONFIG.author.p2pId : (infos[0].p2pId || CONFIG.author.p2pId);\n` +
  `    if (liveActId && liveP2pId) {\n` +
  `      authorTarget = { alias: "默认助力位", uid: null, shareId: CONFIG.author.shareId, actId: liveActId, p2pId: liveP2pId, author: true };\n` +
  `    }\n` +
  `  }`;

if (src.includes(myAuthorBlock)) {
  applied.push('实时 actId 逻辑（已是定制版）');
} else if (src.includes(upstreamAuthorBlock)) {
  src = src.replace(upstreamAuthorBlock, myAuthorBlock);
  applied.push('实时 actId 逻辑');
} else {
  console.error(
    '[apply-custom] ⚠ 上游 shangou_daily.js 的 authorTarget 逻辑变了，未自动改写入，\n' +
      '请人工检查 CONFIG.author 相关代码段后更新 scripts/apply-custom.js',
  );
}

// 4) 清理作者的推广文案/残留码
src = src.replace(/724W87/g, MY_CODE);
src = src.replace(/作者助力码/g, '默认助力码');
src = src.replace(/作者的邀请位（第一个助力必须给作者）/g, '默认邀请位（第一个助力优先给到此处配置的目标）');
src = src.replace(/默认即作者位：别人拉库后不改也能把"第一个助力"给到作者/g, '默认邀请位：第一个助力优先给到此处配置的目标');
src = src.replace(/作者账号 uid（unb）/g, '默认助力账号 uid（unb）');
src = src.replace(/若本次运行里包含作者账号/g, '若本次运行里包含该账号');
src = src.replace(/作者账号就在本次运行里/g, '对应账号就在本次运行里');
src = src.replace(/alias: "作者"/g, 'alias: "默认助力位"');

fs.writeFileSync(file, src);

// 校验：不能残留作者码或空 shareId
const after = fs.readFileSync(file, 'utf8');
const problems = [];
if (after.includes('724W87')) problems.push('仍残留作者助力码 724W87');
if (!after.includes(MY_CODE)) problems.push('助力码未写入');
if (!after.includes(MY_SHARE_ID.slice(0, 40))) problems.push('shareId 未写入');

if (problems.length) {
  console.error('[apply-custom] 校验失败：' + problems.join('；'));
  process.exit(1);
}

console.log('[apply-custom] 已应用：' + (applied.join('、') || '无变化'));
