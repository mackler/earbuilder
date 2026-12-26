module Lifecycle where

data Reviewer = Model | Human deriving (Eq,Read,Show)
data Decision = Passed | Failed | Unsure deriving (Eq,Read,Show)
data Evaluation = Independent Reviewer Decision [Decision] deriving (Eq,Read,Show)
data Disposition = AwaitingReview | Reviewed | NeedsRepair deriving (Eq,Read,Show)

-- Preserve dissent. A group-level counterexample cannot excuse an invalid item.
adjudicate :: [Evaluation] -> Disposition
adjudicate [] = AwaitingReview
adjudicate reviews
  | all passes reviews = Reviewed
  | otherwise = NeedsRepair
  where passes (Independent _ group items) = group == Passed && not (null items) && all (== Passed) items
