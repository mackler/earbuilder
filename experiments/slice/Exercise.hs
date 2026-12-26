module Exercise (Exercise, exercise, utterances) where
import Data.Char (isSpace)

newtype Statement = Statement String
newtype Question = Question String
newtype Answer = Answer String
data Exercise = Exercise Statement Question Answer

exercise :: String -> String -> String -> Either String Exercise
exercise s q a
  | any (all isSpace) [s,q,a] = Left "empty utterance"
  | otherwise = Right (Exercise (Statement s) (Question q) (Answer a))

utterances :: Exercise -> (String,String,String)
utterances (Exercise (Statement s) (Question q) (Answer a)) = (s,q,a)
