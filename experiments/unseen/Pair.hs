import Person
import Mutation
import Data.Char (isUpper,toUpper)
import qualified Data.Text as T
import Data.List (intercalate,nub)
import Text.Read (readMaybe)

-- Columns: UD person, SNK source tag, offset, surface, sentence, tag=form analyses.
pair :: [String] -> Either String [String]
pair (p:tag:n:surface:sentence:analyses) = do
  person <- case p of {"1" -> Right Speaker; "2" -> Right Addressee; _ -> Left "person"}
  (other,wanted) <- maybe (Left "incompatible source tag") Right (counterpart person tag)
  index <- maybe (Left "offset") Right (readMaybe n)
  alternative <- case nub [f | a <- analyses, let (t,rest) = break (=='=') a,
                              t == wanted, '=':f <- [rest]] of
    [f] -> Right f
    _ -> Left "missing or ambiguous counterpart"
  let word = case (surface,alternative) of
        (s:_,c:cs) | isUpper s -> toUpper c:cs
        _ -> alternative
  mutated <- either (Left . show) Right (replaceAt sentence index surface word)
  pure [wanted,word,mutated,answer person,answer other]
  where answer Speaker = "Hovoriaci."; answer Addressee = "Oslovený."
pair _ = Left "invalid adapter record"

main :: IO ()
main = interact (unlines . map (intercalate "\t" . either (\e -> ["reject",e]) ("ok":) . pair .
                       map T.unpack . T.splitOn (T.singleton '\t') . T.pack) . lines)
