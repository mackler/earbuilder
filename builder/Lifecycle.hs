module Lifecycle where

data Reviewer = Model | Human deriving (Eq,Read,Show)
data Decision = Passed | Failed | Unsure deriving (Eq,Read,Show)
data Evaluation = Independent Reviewer Decision [Decision] deriving (Eq,Read,Show)
data Disposition = AwaitingReview | Reviewed | NeedsRepair deriving (Eq,Read,Show)

-- Preserve dissent. A group-level counterexample cannot excuse an invalid item.
adjudicate :: [Evaluation] -> Disposition
adjudicate = admit 1

passes :: Evaluation -> Bool
passes (Independent _ group items) = group == Passed && not (null items) && all (== Passed) items

-- | Admit only when at least the required number of completed independent
-- evaluations all pass; any failing or uncertain evaluation needs repair.
admit :: Int -> [Evaluation] -> Disposition
admit required reviews
  | any (not . passes) reviews = NeedsRepair
  | length reviews < max 1 required = AwaitingReview
  | otherwise = Reviewed
