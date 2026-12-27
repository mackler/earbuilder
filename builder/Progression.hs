module Progression where

import Data.List (intercalate,nub)
import Text.Read (readMaybe)

data Evidence = Guided | Assisted | Unaided deriving (Show,Enum,Bounded,Eq)
data Result = Good | Miss | Uncertain deriving (Show,Enum,Bounded,Eq)
data Difficulty = NoIssue | Sound | Sense | Inflection | Vocabulary | Syntax | Memory | Time | Ambiguity | Recording | NovelContext | Question | Instruction | Visual | Statement | Production deriving (Show,Enum,Bounded,Eq)
data Trial = Trial Evidence Result Int Bool Difficulty
data Decision = Study | ContinueGroup | RepeatGroup | Advance | Focus | Shorten | AdjustPause | Flag | MoreContexts | PrepareQuestion | PrepareTask deriving (Show,Eq)
newtype Policy = Policy Int
defaultPolicy :: Policy
defaultPolicy = Policy 2

-- Group completion is an exposure constraint. Advancement also needs varied
-- unaided correct responses and the absence of outstanding failed cells.
decide :: Policy -> Trial -> Decision
decide _ (Trial Guided _ _ _ _) = Study
decide _ (Trial _ result _ complete issue) | result /= Good = case issue of
    Sound -> Focus
    Sense -> Focus
    Inflection -> Focus
    Question -> PrepareQuestion
    Instruction -> PrepareTask
    Visual -> PrepareTask
    Statement -> Shorten
    Production -> AdjustPause
    Vocabulary -> Shorten
    Syntax -> Shorten
    Memory -> Shorten
    Time -> AdjustPause
    Ambiguity -> Flag
    Recording -> Flag
    NovelContext -> MoreContexts
    NoIssue -> if complete then RepeatGroup else ContinueGroup
decide _ (Trial _ _ _ False _) = ContinueGroup
decide _ (Trial Assisted _ _ True _) = RepeatGroup
decide (Policy minimumContexts) (Trial Unaided Good varied True _)
    | varied >= minimumContexts = Advance
    | otherwise = RepeatGroup
decide _ _ = RepeatGroup

-- Ship the real policy in standalone decks. Browser indexes this finite table;
-- threshold comparison is parameterized by the learner at presentation time.
policyTable :: String
policyTable = unlines [intercalate "\t" [show evidence,show result,show enough,show complete,show issue,show decision]
    | evidence <- [minBound..maxBound], result <- [minBound..maxBound],
      enough <- [False,True], complete <- [False,True], issue <- [minBound..maxBound],
      let decision = decide defaultPolicy (Trial evidence result (if enough then 2 else 0) complete issue)]

newtype PublishedOccurrence = PublishedOccurrence String deriving (Read,Show,Eq)
data AudioAsset = Isolated String | Expression String | PublishedSpeech PublishedOccurrence deriving (Read,Show,Eq)
data VisualAsset = Still String | OrderedFrames [String] | Animation String deriving (Read,Show,Eq)
data LearningStage = Preparation AudioAsset | AssessmentGroup String | TransferGroup PublishedOccurrence String deriving (Read,Show,Eq)
newtype LearningSequence = LearningSequence [LearningStage] deriving (Read,Show,Eq)

-- Published transfer must have a separate source identity from guided material.
checkPath :: String -> Either String ()
checkPath input = case readMaybe input of
  Just (LearningSequence stages) ->
    let seen = [src | Preparation (PublishedSpeech src) <- stages]
        tests = [src | TransferGroup src _ <- stages]
    in if null seen || not (any isAssessment stages) then Left "Missing published preparation or assessment group"
       else if any (`elem` seen) tests then Left "Transfer source already used in preparation"
       else Right ()
  Nothing -> Left "Malformed learning stages"
  where isAssessment (AssessmentGroup _) = True
        isAssessment _ = False


checkVisuals :: String -> Either String ()
checkVisuals input = case (readMaybe input :: Maybe [VisualAsset]) of
  Just assets | all valid assets -> Right ()
              | otherwise -> Left "Ordered action frames need distinct visible states"
  Nothing -> Left "Invalid visual sequence"
  where valid (Still name) = not (null name)
        valid (OrderedFrames frames) = length (nub frames) >= 2 && all (not . null) frames
        valid (Animation name) = not (null name)
