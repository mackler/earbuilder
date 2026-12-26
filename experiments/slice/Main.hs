module Main where
import Domain
import Review (productiveEvidence)
import qualified Data.Set as Set
import System.Environment (getArgs)
import System.Exit (die)
import System.FilePath ((</>))
import System.Directory (createDirectoryIfMissing)
import GHC.Clock (getMonotonicTimeNSec)
import System.Process (readProcess, callProcess)
import Data.List (intercalate)
import Text.Read (readMaybe)
import qualified Data.Text as T

parseOccurrence :: String -> Either String Occurrence
parseOccurrence row = case map T.unpack (T.splitOn (T.singleton '\t') (T.pack row)) of
  [citation,i,n,word,tag,features,s] | Just start <- readMaybe n ->
    Right (Occurrence citation i start word tag features s)
  _ -> Left "Invalid source-adapter record"

main :: IO ()
main = do
  args <- getArgs
  case args of
    ["unseen", corpus, morphology, output] ->
      callProcess "../unseen/run.sh" [corpus, morphology, output]
    ["response", "odmietnuť", response] -> do
      lexicon <- Set.fromList . lines <$> readFile "sample/refusal/lemma-forms.txt"
      print (productiveEvidence lexicon "odmietol" "Odmietol ju." ["Neprijal ju."] response)
    [word, corpus, morphology, output, piper, voice] -> do
      lemma <- case word of
        "pod" -> pure Pod
        "odmietnuť" -> pure Odmietnut
        "vziať" -> pure Vziat
        _ -> die "Supported lemmas: pod, odmietnuť, vziať"
      let inventory@(Target _ _ _ _ spelling) = target lemma
      createDirectoryIfMissing True output
      raw <- readProcess "python3" ["acquire.py", word, spelling, corpus, morphology, output] ""
      start <- getMonotonicTimeNSec
      occurrences <- either die pure (traverse parseOccurrence (lines raw))
      writeFile (output </> "target.txt") (show inventory ++ "\n")
      let fields = ["strategy","locator","token","offset","form","source_tag","ud_features",
                    "original","replacement","variant","question","answer","variant_answer","verdict"]
          trials = [intercalate "\t" [show method,locator o,token o,show (offset o),surface o,
                     sourceTag o,udFeatures o,original o,replacement c,either show id changed,
                     question c,baseAnswer c,maybe "" id (alternativeAnswer c),decision]
                   | method <- [SourceFirst,ContrastFirst], o <- select method lemma occurrences,
                     c <- templates lemma o, let (changed, decision) = evaluate o c]
      writeFile (output </> "attempts.tsv") (unlines (intercalate "\t" fields:trials))
      end <- getMonotonicTimeNSec
      writeFile (output </> "generation-seconds.txt") (show (fromIntegral (end-start)/1e9 :: Double))
      callProcess "python3" ["finish.py", word, output, piper, voice]
    _ -> die "Usage (from experiments/slice): runghc Main.hs LEMMA UD_FILE MORPH_XZ NEW_DIR PIPER_BIN VOICE_ONNX"
