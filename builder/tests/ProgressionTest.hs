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
  check "varied unaided group" (decide defaultPolicy (Trial Unaided Good 2 True NoIssue) == Advance)
