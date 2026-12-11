import { describe, expect, it } from 'vitest';

import { withRetry } from '../scripts/lib/publicdata.js';

describe('publicData download retry', () => {
  it('retries the whole operation until it succeeds', async () => {
    let calls = 0;

    const result = await withRetry(
      'download test',
      async () => {
        calls += 1;
        if (calls < 3) {
          throw new Error('stream aborted');
        }
        return 'ok';
      },
      3,
      0,
    );

    expect(result).toBe('ok');
    expect(calls).toBe(3);
  });

  it('reports the last error after the final attempt', async () => {
    let calls = 0;

    await expect(
      withRetry(
        'download https://example.test/archive.tar.bz2',
        async () => {
          calls += 1;
          throw new Error(`attempt ${calls} failed`);
        },
        2,
        0,
      ),
    ).rejects.toThrow(
      'Failed to download https://example.test/archive.tar.bz2: attempt 2 failed',
    );
    expect(calls).toBe(2);
  });
});
