module Main where
import Lifecycle
import Control.Monad (unless)
main = do
  unless (adjudicate [] == AwaitingReview) (fail "empty reviews")
  unless (adjudicate [Independent Model Passed [Passed,Unsure]] == NeedsRepair) (fail "uncertain individual blocks group")
  unless (adjudicate [Independent Human Passed [Passed]] == Reviewed) (fail "valid aggregate")
  unless (adjudicate [Independent Model Passed [Passed], Independent Human Failed [Passed]] == NeedsRepair) (fail "retain disagreement")
