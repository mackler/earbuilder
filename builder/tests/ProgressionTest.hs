module Main where
import Progression
import Control.Monad (unless)
check label condition = unless condition (fail label)
main = do
  check "guided study cannot advance assessment" (decide defaultPolicy (Trial Guided Good 2 True NoIssue) == Study)
  check "distractor outstanding" (decide defaultPolicy (Trial Unaided Good 2 False NoIssue) == ContinueGroup)
  check "memorized trial" (decide defaultPolicy (Trial Unaided Good 1 True NoIssue) == RepeatGroup)
  check "assisted success" (decide defaultPolicy (Trial Assisted Good 2 True NoIssue) == RepeatGroup)
  check "acoustic intervention" (decide defaultPolicy (Trial Unaided Miss 0 False Sound) == Focus)
  check "question uncertainty returns to question" (decide defaultPolicy (Trial Unaided Uncertain 0 False Question) == PrepareQuestion)
  check "visual interpretation returns to task" (decide defaultPolicy (Trial Unaided Miss 0 False Visual) == PrepareTask)
  check "spoken output does not lower lexical level" (decide defaultPolicy (Trial Unaided Miss 0 False Production) == AdjustPause)
  check "varied unaided group" (decide defaultPolicy (Trial Unaided Good 2 True NoIssue) == Advance)
