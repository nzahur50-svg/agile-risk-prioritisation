-- Questions you can ask the data, one query at a time.
--
-- Build the database first:   python3 analysis/build_database.py
-- Then open data/project_risk.sqlite in VS Code (SQLite Viewer), or run:
--     sqlite3 data/project_risk.sqlite < analysis/queries.sql
--
-- Nothing here changes the data. Every query only reads.
-- `it_projects` is the 1,381 IT projects the study models; `projects` is all 4,000.


-- 1. How many projects of each kind are in the file?
SELECT Project_Type, COUNT(*) AS projects
FROM projects
GROUP BY Project_Type
ORDER BY projects DESC;


-- 2. How are the four risk levels spread across the IT projects?
--    This is the baseline the model has to beat: always guessing "Medium" would be
--    right 38% of the time.
SELECT * FROM risk_counts;


-- 3. Which agile methods do the IT projects use?
SELECT Methodology_Used, COUNT(*) AS projects
FROM it_projects
GROUP BY Methodology_Used
ORDER BY projects DESC;


-- 4. Does schedule pressure look different at each risk level?
--    If the factor carries information, the averages should climb as risk rises.
SELECT Risk_Level,
       COUNT(*)                        AS projects,
       ROUND(AVG(Schedule_Pressure), 3) AS avg_schedule_pressure,
       ROUND(AVG(Team_Turnover_Rate), 3) AS avg_turnover,
       ROUND(AVG(Change_Request_Frequency), 2) AS avg_change_requests
FROM it_projects
GROUP BY Risk_Level
ORDER BY CASE Risk_Level WHEN 'Low' THEN 1 WHEN 'Medium' THEN 2
                         WHEN 'High' THEN 3 ELSE 4 END;


-- 5. Same question for a factor recorded as words rather than numbers:
--    how does requirement stability line up with risk?
SELECT Requirement_Stability,
       SUM(Risk_Level = 'Low')      AS low,
       SUM(Risk_Level = 'Medium')   AS medium,
       SUM(Risk_Level = 'High')     AS high,
       SUM(Risk_Level = 'Critical') AS critical
FROM it_projects
GROUP BY Requirement_Stability;


-- 6. The 48 factors, and which ones the study treats as levers
--    (something a project manager can act on).
SELECT position, factor, kind, is_lever
FROM factors
ORDER BY position;


-- 7. The range of every number the dashboard asks you for. Values outside these
--    ranges are outside anything the model has seen, which is why the Jira import
--    caps them and says so.
SELECT 'Team_Size' AS factor, MIN(Team_Size) AS lowest, MAX(Team_Size) AS highest FROM it_projects
UNION ALL SELECT 'Schedule_Pressure', MIN(Schedule_Pressure), MAX(Schedule_Pressure) FROM it_projects
UNION ALL SELECT 'Team_Turnover_Rate', MIN(Team_Turnover_Rate), MAX(Team_Turnover_Rate) FROM it_projects
UNION ALL SELECT 'Change_Request_Frequency', MIN(Change_Request_Frequency), MAX(Change_Request_Frequency) FROM it_projects
UNION ALL SELECT 'External_Dependencies_Count', MIN(External_Dependencies_Count), MAX(External_Dependencies_Count) FROM it_projects
UNION ALL SELECT 'Communication_Frequency', MIN(Communication_Frequency), MAX(Communication_Frequency) FROM it_projects;


-- 8. Look at one project in full. Change the ID to any you like.
SELECT * FROM it_projects WHERE Project_ID = 'PROJ_0002';


-- 9. The projects the dashboard's "worst case" preset resembles:
--    high pressure, unstable requirements, people leaving.
SELECT Project_ID, Risk_Level, Schedule_Pressure, Team_Turnover_Rate,
       Requirement_Stability, Change_Request_Frequency
FROM it_projects
WHERE Schedule_Pressure > 0.6
  AND Team_Turnover_Rate > 0.3
  AND Requirement_Stability = 'Volatile'
ORDER BY Schedule_Pressure DESC
LIMIT 20;
