module Review where
import Data.Char (isLetter, isMark, toLower)
import Data.List (nub)
import qualified Data.Set as S

data Placement = Statement | Question | Answer deriving (Eq, Show)
data Retrieval = TargetUsed | MeaningWithoutTarget | NeedsReview deriving (Eq, Show)

tokens :: String -> [String]
tokens = words . map normalize
  where normalize c | isLetter c || isMark c = toLower c
                    | otherwise = ' '

placements :: S.Set String -> (String,String,String) -> [Placement]
placements vocabulary (s,q,a) =
  [p | (p,text) <- [(Statement,s),(Question,q),(Answer,a)],
       any (`S.member` vocabulary) (tokens text)]

-- Only curated alternatives can be recognized. Unknown paraphrases go to review.
assessResponse :: String -> [String] -> String -> Retrieval
assessResponse model alternatives response
  | tokens response == tokens model = TargetUsed
  | tokens response `elem` map tokens (nub alternatives) = MeaningWithoutTarget
  | otherwise = NeedsReview

data Meaning = Recognized | Undetermined deriving (Eq, Show)
data ProductiveEvidence = ProductiveEvidence { meaning :: Meaning, lemmaSpelling :: Bool,
    intendedForm :: Bool } deriving (Eq, Show)

productiveEvidence :: S.Set String -> String -> String -> [String] -> String -> ProductiveEvidence
productiveEvidence lexicon form model alternatives answer =
  ProductiveEvidence judgment (any (`S.member` lexicon) wordsGiven) (form `elem` wordsGiven)
  where
    wordsGiven = tokens answer
    judgment = case assessResponse model alternatives answer of
      NeedsReview -> Undetermined
      _ -> Recognized
