import System.Environment (getArgs)
import System.Process (readProcess)
import Text.Read (readMaybe)
import System.Timeout (timeout)
import Control.Monad (unless)

data Case = Genitive deriving (Eq, Show)
data Number = Plural deriving (Eq, Show)
data Analysis = Nominal String Case Number | Unmapped String deriving (Eq, Show)

decode :: String -> Analysis
decode "SSfp2" = Nominal "feminine" Genitive Plural
decode tag = Unmapped tag

main :: IO ()
main = do
  [path] <- getArgs
  corpus <- readFile path
  let hits = [tag | row <- lines corpus, (_:"rúk":"ruka":"NOUN":tag:_) <- [words row]]
  unless (length hits == 4 && all ((== Nominal "feminine" Genitive Plural) . decode) hits)
    (fail "Unexpected corpus analysis")
  count <- readProcess "sqlite3" [":memory:", "select 4;"] ""
  unless ((readMaybe count :: Maybe Int) == Just (length hits)) (fail "Bad count")
  unless (decode "?" == Unmapped "?") (fail "Unknown tag lost")
  boundary <- timeout 20000 (readProcess "sleep" ["1"] "")
  unless (boundary == Nothing) (fail "Expected timeout")
  spoken <- readProcess "espeak-ng" ["-q","-x","-v","sk","rúk"] ""
  unless (not (null spoken)) (fail "Missing phonemes")
  print (length hits, map decode hits, spoken)
