export function roundHalfEven(cents) {
  const floor = Math.floor(cents);
  const rest = cents - floor;
  if (rest !== 0.5) return Math.round(cents);
  return floor % 2 === 0 ? floor : floor + 1;
}
