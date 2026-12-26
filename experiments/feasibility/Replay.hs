import System.Environment (getArgs)
import System.Process (readProcess)
import Control.Monad (unless)
import Data.Char (isSpace)
import Text.ParserCombinators.ReadP

data Verdict = Uncertain deriving (Eq, Show)

-- The mock wire contract has exactly one field and one supported value.
-- A real provider adapter needs a full JSON decoder and schema validation.
verdict :: ReadP Verdict
verdict = do
  let token symbol = skipSpaces >> string symbol
  _ <- token "{"
  _ <- token "\"judgment\""
  _ <- token ":"
  _ <- token "\"uncertain\""
  _ <- token "}"
  skipMany (satisfy isSpace)
  eof
  pure Uncertain

main :: IO ()
main = do
  [base] <- getArgs
  let request path = readProcess "curl" ["--noproxy","*","-fsS","--max-time","3",
                       "-H","Content-Type: application/json","--data-binary","@-",base ++ path]
                       "{\"lemma\":\"vziať\"}"
  good <- request "/valid"
  bad <- request "/invalid"
  unless (map fst (readP_to_S verdict good) == [Uncertain] && null (readP_to_S verdict bad))
    (fail "Unexpected replay verdict")
  putStrLn "Decoded uncertain and rejected malformed schema."
