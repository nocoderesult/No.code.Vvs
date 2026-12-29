// Marca S&T: singurul loc în care sunt scrise culorile și fonturile. Orice pagină, scenă sau planșă le ia de aici.
export const C = {
  noapte: '#050608',
  fond: '#090c11',
  otel: '#10151d', // negru rece
  hartie: '#eef0f2',
  text: '#c3c9d2',
  ceata: '#8f98a4', // alb de machetă, text, text mic
  aurSus: '#f4e9cf',
  aur: '#cdb68a',
  aurJos: '#8a7048', // auriul monogramei
  rosu: '#d4372c', // doar markerul: cerc, X, scris de mână
  galben: '#ffc52e', // un singur cuvânt: RUN
};
export const FONT = { mare: 'Bodoni', titlu: 'BodoniTitlu', text: 'Manrope', mono: 'Mono', produs: 'Geist' }; // Geist: stilul „produs”, singură în toată reclama
export const fonturi = () =>
  Promise.all(
    [
      ['600 200px Bodoni', 'AĂÎȘȚaăîșț&'],
      ['600 100px BodoniTitlu', 'AĂÎȘȚaăîșț'],
      ['italic 600 100px BodoniTitlu', 'AĂÎȘȚaăîșț'],
      ['700 60px Manrope', 'AĂÎȘȚaăîșț'],
      ['500 60px Manrope', 'aăîșț'],
      ['800 60px Manrope', 'aăîșț'],
      ['500 30px Mono', 'aăîșț'],
      ['700 30px Mono', 'aăîșț'],
      ['600 122px Geist', 'AĂÎȘȚaăîșț'],
      ['500 44px Geist', 'AĂÎȘȚaăîșț'],
    ].map(([f, s]) => document.fonts.load(f, s)),
  );
