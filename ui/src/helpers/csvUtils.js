export const getUniqueValues = (rows, key) =>
  [...new Set(rows.map((r) => r[key]).filter(Boolean))];

export const truncateText = (text, wordLimit = 5) => {
  const words = text.split(" ");
  const short = words.slice(0, wordLimit).join(" ");
  return words.length > wordLimit ? `${short}…` : short;
};
