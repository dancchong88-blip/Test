/**
 * Preview router — serves factory-built sites from R2.
 *
 * Routing modes (both active simultaneously):
 *   subdomain  <slug>.<PREVIEW_SUFFIX>/...   when PREVIEW_SUFFIX is set and
 *                                            a wildcard route points here
 *   path       <any-host>/<slug>/...         e.g. the *.workers.dev URL
 *
 * Upload API (used by pipeline/deploy.py):
 *   PUT /__upload/<slug>/<path>   body = file, Content-Type honored
 *   Authorization: Bearer <DEPLOY_TOKEN>  (wrangler secret)
 *
 * Every served page gets X-Robots-Tag: noindex — previews must never index,
 * whatever the HTML says.
 */

const HTML = 'text/html; charset=utf-8';

export default {
  async fetch(request, env) {
    const url = new URL(request.url);

    if (url.pathname.startsWith('/__upload/')) {
      return handleUpload(request, env, url);
    }

    if (request.method !== 'GET' && request.method !== 'HEAD') {
      return new Response('Method not allowed', { status: 405 });
    }

    const host = (request.headers.get('host') || '').toLowerCase();
    const suffix = (env.PREVIEW_SUFFIX || '').toLowerCase();

    let slug;
    let path;
    if (suffix && host.endsWith('.' + suffix)) {
      slug = host.slice(0, -(suffix.length + 1));
      path = url.pathname;
    } else {
      const segments = url.pathname.split('/').filter(Boolean);
      slug = segments[0] || '';
      path = '/' + segments.slice(1).join('/');
      if (url.pathname.endsWith('/') && path !== '/') path += '/';
      if (url.pathname.length > 1 && !url.pathname.startsWith('/' + slug)) {
        return new Response('Not found', { status: 404 });
      }
    }

    if (!slug) {
      return new Response('Preview host. Nothing at the root.', {
        status: 404,
        headers: { 'content-type': 'text/plain', 'x-robots-tag': 'noindex' },
      });
    }

    // Canonical trailing slash for extensionless page URLs, preserving mode.
    if (!path.endsWith('/') && !/\.[a-z0-9]+$/i.test(path)) {
      url.pathname = url.pathname + '/';
      return Response.redirect(url.toString(), 301);
    }
    if (path.endsWith('/')) path += 'index.html';

    const key = slug + path;
    const object = await env.PREVIEWS.get(key);
    if (!object) {
      return new Response('Not found', {
        status: 404,
        headers: { 'content-type': HTML, 'x-robots-tag': 'noindex' },
      });
    }

    const headers = new Headers();
    object.writeHttpMetadata(headers);
    headers.set('etag', object.httpEtag);
    headers.set('x-robots-tag', 'noindex');
    if (!headers.get('content-type')) headers.set('content-type', HTML);
    headers.set(
      'cache-control',
      key.includes('/_astro/') ? 'public, max-age=31536000, immutable' : 'public, max-age=300',
    );
    return new Response(request.method === 'HEAD' ? null : object.body, { headers });
  },
};

async function handleUpload(request, env, url) {
  const auth = request.headers.get('authorization') || '';
  if (!env.DEPLOY_TOKEN || auth !== `Bearer ${env.DEPLOY_TOKEN}`) {
    return new Response('Unauthorized', { status: 401 });
  }

  const key = decodeURIComponent(url.pathname.slice('/__upload/'.length));
  if (!key || key.includes('..')) {
    return new Response('Bad key', { status: 400 });
  }

  if (request.method === 'PUT') {
    await env.PREVIEWS.put(key, request.body, {
      httpMetadata: {
        contentType: request.headers.get('content-type') || 'application/octet-stream',
      },
    });
    return new Response(JSON.stringify({ ok: true, key }), {
      headers: { 'content-type': 'application/json' },
    });
  }

  if (request.method === 'DELETE') {
    // key here is a slug prefix; delete that site's objects in pages.
    let cursor;
    let removed = 0;
    do {
      const listing = await env.PREVIEWS.list({ prefix: key + '/', cursor });
      await Promise.all(listing.objects.map((o) => env.PREVIEWS.delete(o.key)));
      removed += listing.objects.length;
      cursor = listing.truncated ? listing.cursor : undefined;
    } while (cursor);
    return new Response(JSON.stringify({ ok: true, removed }), {
      headers: { 'content-type': 'application/json' },
    });
  }

  return new Response('Method not allowed', { status: 405 });
}
