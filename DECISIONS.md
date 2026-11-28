\# DECISIONS.md



\## 1. Technician visit



I would send the volunteer technician to \*\*S05 first\*\*. Its humidity channel contains 451 readings above the physically possible 100% limit, reaching 105%. The maintenance log also records abnormal humidity behaviour. This affects a substantial amount of data and makes the humidity channel unreliable.



The technician should compare the sensor against a calibrated portable hygrometer, inspect its wiring and enclosure, and recalibrate or replace it if the comparison confirms a fault.



My second choice is \*\*S06\*\*. It has 36 timestamps with conflicting records around the battery replacement and logger reboot on 24 March. The technician should inspect the logger clock, stored records and configuration. I prioritise S05 because the humidity fault affects hundreds of readings, whereas S06's issue is concentrated around a specific period.



\## 2. Least certain flag



The S06 conflicting-duplicate flag is my least certain finding. The checker identifies 36 timestamps with differing records, but the CSV alone cannot establish which measurement is correct or whether the logger created the records during its reboot.



The evidence supporting the flag is that multiple different measurements share the same timestamp, close to the documented battery replacement. The evidence against treating every record as invalid is that the sensor readings themselves may still be genuine, and the duplicate timestamps could be a logging or clock-configuration issue.



The original logger files, device clock settings and maintenance records would help settle this. Until then, I would preserve the raw records and avoid using the conflicting observations in time-sensitive analysis.



\## 3. Where AI was wrong



An early version of the AI-assisted checker treated all duplicate timestamps and missing intervals as reasons to exclude data. That was too broad. Exact duplicate rows can be corrected by retaining one copy, while a missing interval should be documented rather than used to reject all surrounding observations.



The early checker also relied on broad physical limits. A value passing those limits is not automatically accurate, and a value outside them needs investigation before drawing conclusions about the sensor. I revised the logic to distinguish exact duplicates, conflicting duplicates and missing intervals. I would still manually review the resulting flags against maintenance and GPS evidence.



\## 4. Automation at 500 unattended stations



I would automate routine format checks, missing-value detection, timestamp consistency, exact duplicate removal in a derived dataset, and broad physical-range screening. These checks are repeatable and can be monitored centrally.



I would not fully automate sensor replacement decisions, calibration corrections, or the rejection of unusual climate events. Those decisions need supporting evidence such as nearby station comparisons, GPS and logger diagnostics, maintenance records, and reference instruments. The system should flag uncertain cases for human review and preserve the original data with an audit trail.



## 5. Approximate solar-noon calculation for S04, 20 March 2025

Solar noon is when the Sun reaches its highest point in the sky. It is not necessarily 12:00 UTC because it depends on longitude and the equation of time.

From `stations.csv`, S04 is located at longitude 105.146° W.

Using the approximate equation of time of −7 minutes for 20 March 2025:

Solar noon UTC = 720 − (4 × longitude_east) − EoT

- Longitude = −105.146°
- Equation of time ≈ −7 minutes
- Solar noon = 720 − (4 × −105.146) − (−7)
- Solar noon ≈ 1147.584 minutes after midnight
- **Estimated solar noon ≈ 19:08 UTC**

This is an approximate estimate. It is useful for checking whether the daily peak in global horizontal irradiance (GHI) occurs at a physically plausible time. It is a sanity check, not proof that the radiation sensor is calibrated.


