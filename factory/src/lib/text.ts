/* Meta description budget: cut at a word boundary, never mid-claim. */
export function clampDescription(text: string, limit = 165): string {
  if (text.length <= limit) return text;
  return text.slice(0, limit).replace(/[,;:\s]+\S*$/, '') + '…';
}
