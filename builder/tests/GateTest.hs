module Main where
import Lifecycle
import Control.Monad (unless)
main = do
  unless (adjudicate [] == AwaitingReview) (fail "empty reviews")
  unless (adjudicate [Independent Model Passed [Passed,Unsure]] == NeedsRepair) (fail "uncertain individual blocks group")
  unless (adjudicate [Independent Human Passed [Passed]] == Reviewed) (fail "valid aggregate")
  unless (adjudicate [Independent Model Passed [Passed], Independent Human Failed [Passed]] == NeedsRepair) (fail "retain disagreement")
  let admitCases =
        [ (2,[Independent Model Passed [Passed]],AwaitingReview)
        , (2,[Independent Model Passed [Passed],Independent Model Passed [Passed,Passed]],Reviewed)
        , (2,[Independent Model Passed [Passed],Independent Model Failed [Passed]],NeedsRepair)
        , (2,[Independent Model Passed [Unsure]],NeedsRepair)
        , (2,[],AwaitingReview)
        , (0,[],AwaitingReview) ]
      admitMismatches = [ (n,rs,want,got) | (n,rs,want) <- admitCases, let got = admit n rs, got /= want ]
  unless (null admitMismatches) (fail ("admit mismatches: " ++ show admitMismatches))
