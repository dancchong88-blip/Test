/* Motif presentation shapes: strips are wide horizon compositions placed at
   section bottoms; tiles are repeating patterns used as masked fills. */
export const MOTIF_SHAPE: Record<string, 'strip' | 'tile'> = {
  ridge: 'strip',
  airflow: 'strip',
  pipe: 'strip',
  circuit: 'strip',
  tread: 'strip',
  skyline: 'strip',
  sheen: 'strip',
  canopy: 'strip',
  brushline: 'strip',
  frame: 'strip',
  shield: 'strip',
  toolline: 'strip',
  shingle: 'tile',
  grid: 'tile',
};

export const motifShape = (kind: string): 'strip' | 'tile' =>
  MOTIF_SHAPE[kind] ?? 'tile';
