import Exercise
import Review
import qualified Data.Set as Set
import qualified Data.Text as T
import Data.List (intercalate)
import System.Environment (getArgs)
import System.Exit (die)

main :: IO ()
main = do
  [path, form] <- getArgs
  lexicon <- Set.fromList . lines <$> readFile path
  rows <- lines <$> getContents
  mapM_ (audit lexicon form) rows

audit :: Set.Set String -> String -> String -> IO ()
audit lexicon form row = case map T.unpack (T.splitOn (T.singleton '\t') (T.pack row)) of
  [s,q,a] -> case exercise s q a of
    Left err -> die err
    Right item -> putStrLn $ intercalate "\t"
      [show (placements (Set.singleton form) (utterances item)), show (placements lexicon (utterances item))]
  _ -> die "expected three tab-separated utterances"
