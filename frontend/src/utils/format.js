// "2026-11-03" -> "03/11/2026" (sem passar por Date, para não sofrer com fuso horário).
export function formatDate(iso) {
  return iso ? iso.split("-").reverse().join("/") : "";
}

// Data e hora vindas do servidor (ex.: mensagem) no horário local: "22/11/2026, 14:05".
export function formatDateTime(iso) {
  return iso ? new Date(iso).toLocaleString("pt-BR", { dateStyle: "short", timeStyle: "short" }) : "";
}
