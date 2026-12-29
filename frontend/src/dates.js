// The API sends dates as DD-MM-YYYY, which Plotly treats as plain text
export const toIsoDate = (date) => date.split('-').reverse().join('-');
