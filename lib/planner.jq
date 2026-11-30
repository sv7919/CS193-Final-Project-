def class_sections:
  . as $tasks |
  # First appearance follows priority order; keep that order within each class.
  (reduce .[] as $task ([]; if index($task.class) == null then . + [$task.class] else . end))[] as $class |
  "", "\($class)",
  ($tasks[] | select(.class == $class) |
    "[ ] \(.title) — due \(.due_date)\(if .overdue then " [OVERDUE]" else "" end) (priority \(.priority)/5)\(if .exam_date != null then " | Exam: \(.exam_date)" else "" end)");

def day:
  . as $input |
  if type != "string" then error("date must be YYYY-MM-DD") else
    (strptime("%Y-%m-%d") | mktime) as $t |
    if ($t | strftime("%Y-%m-%d")) != $input then error("invalid date: \($input)")
    else $t / 86400 end
  end;
def valid_task:
  type == "object" and
  (.title | type == "string" and length > 0) and
  (.class | type == "string" and length > 0) and
  (.priority | type == "number" and . >= 1 and . <= 5 and floor == .) and
  ((has("completed") | not) or (.completed | type == "boolean"));

$config[0] as $c | ($today | day) as $now |
if type != "array" then error("assignments must be a JSON array") else . end |
map(if valid_task then . else error("invalid assignment: require title, class, priority 1–5, optional boolean completed") end |
  . + {due: (.due_date | day), exam: (if .exam_date == null then null else (.exam_date | day) end)}) |
map(select(.completed != true) |
  . + {overdue: (.due < $now), score:
    ($c.weights.due / ([.due - $now, 0] | max | . + 1) +
     (if .exam != null and .exam >= $now then $c.weights.exam / (.exam - $now + 1) else 0 end) +
     $c.weights.priority * .priority)}) |
sort_by((if .overdue then 0 else 1 end), (-.score), .due, .class, .title) |
.[:$c.top_n] |
if length == 0 then "Nothing is due, enjoy your day!"
else "Good morning, \($c.name)! Your plan for \($today):",
  (map(select(.overdue)) | if length > 0 then "", "OVERDUE", class_sections else empty end),
  (map(select(.overdue | not)) | if length > 0 then "", "TO DO", class_sections else empty end)
end
