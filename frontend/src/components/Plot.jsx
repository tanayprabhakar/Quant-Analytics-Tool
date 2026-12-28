import React from 'react';
import Plotly from 'plotly.js';
import createPlotlyComponent from 'react-plotly.js/factory';

// `plotly.js` is aliased in package.json to the build with only the chart types used here
const create = createPlotlyComponent.default ?? createPlotlyComponent;
const PlotlyChart = create(Plotly);

// Plotly writes axis types and ranges into the layout it is given. Charts share parts of
// theirs, so each one gets a copy.
const Plot = ({ layout, ...props }) => <PlotlyChart {...props} layout={structuredClone(layout)} />;

export default Plot;
