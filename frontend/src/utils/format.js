// "2026-11-03" -> "03/11/2026" (sem passar por Date, para não sofrer com fuso horário).
export function formatDate(iso) {
  return iso ? iso.split("-").reverse().join("/") : "";
}
