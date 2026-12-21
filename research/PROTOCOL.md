# Protocol

Which window detector recovers artificial pulses on held-out background segments from an authentic broadband seismic trace?

## Hypothesis

A classifier using spectral and time-domain summaries will improve recovery at moderate injection strengths, with a possible increase in false alarms.

## Methods

Split nonoverlapping 35-second background windows before the known event into 10 training, six calibration and seven test groups. Test 1.5, 3 and 6 times a filtered-background amplitude scale. Compare maximum STA/LTA with logistic classification and tune both on calibration nulls. For the historical trace, apply three offline bandpasses and mark approximate TauP ak135 phase arrival times.

## Results

At peak scale 3, STA/LTA recovered 1/7 with zero null alarms, versus logistic 7/7 with one null alarm. Modeled P and S arrivals were about 1566 and 2156 seconds after segment start. Those times are model predictions.
