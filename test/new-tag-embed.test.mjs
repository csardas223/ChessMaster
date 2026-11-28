/* NEW tag on link previews (owner 2026-11-28): only the FEATURED (new) mode's share page shows the tagged image, and the
   tagged image is current. Fails when FEATURED changed but `python3 tools/new_tag_embeds.py` was not run. */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { featuredId } from '../tools/build-share.mjs';

const ROOT = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
const rec = JSON.parse(fs.readFileSync(path.join(ROOT, 'data', 'new_embed.json'), 'utf8'));
const slugs = JSON.parse(fs.readFileSync(path.join(ROOT, 'data', 'slugs.json'), 'utf8'));
const page = (slug) => fs.readFileSync(path.join(ROOT, 'play', slug, 'index.html'), 'utf8');
const metaImgs = (html) => [...html.matchAll(/<meta (?:property="og:image"|name="twitter:image") content="([^"]+)"/g)].map((m) => m[1]);

test('data/new_embed.json is for the FEATURED mode (re-run tools/new_tag_embeds.py after changing FEATURED)', () => {
  assert.equal(rec.id, featuredId());
});

test('the tagged image exists, and it is the only file in assets/og/new', () => {
  const dir = path.join(ROOT, 'assets', 'og', 'new');
  const files = fs.existsSync(dir) ? fs.readdirSync(dir) : [];
  if (!rec.id) { assert.deepEqual(files, []); return; }
  assert.match(rec.image, /^assets\/og\/new\/[\w-]+-new-[0-9a-f]{8}\.jpg$/);
  assert.deepEqual(files, [path.basename(rec.image)]);
});

test('only the new mode\'s share page uses the tagged image (og:image and twitter:image)', () => {
  let tagged = 0;
  for (const [id, slug] of Object.entries(slugs)) {
    const imgs = metaImgs(page(slug));
    assert.equal(imgs.length, 2, slug);
    const hasTag = imgs.map((u) => u.includes('/assets/og/new/'));
    if (rec.id && id === rec.id) { assert.deepEqual(hasTag, [true, true], slug); assert.ok(imgs.every((u) => u.endsWith(rec.image)), slug); tagged++; }
    else assert.deepEqual(hasTag, [false, false], slug + ' must not carry the NEW tag');
  }
  assert.equal(tagged, rec.id ? 1 : 0);
});
