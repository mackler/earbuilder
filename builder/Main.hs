module Main where
import Core
import Lifecycle
import qualified Progression
import System.Environment (getArgs)
import Text.Read (readMaybe)
import System.Exit (die)
import Data.List (intercalate)
main :: IO ()
main = do
  input <- getContents
  args <- getArgs
  case args of
    ["policy"] -> putStr Progression.policyTable
    ["check-visuals"] -> either die pure (Progression.checkVisuals input)
    ["check-sequence"] -> either die pure (Progression.checkPath input)
    ["progress"] -> case readMaybe input of
      Just (deck, observations) -> let (seen,pending)=progress deck observations
                                  in mapM_ (putStrLn . unwords) [seen,pending]
      Nothing -> die "Invalid learning deck or observation"
    ["adjudicate"] -> maybe (die "Invalid evaluation record") (print . adjudicate) (readMaybe input)
    ["admit", n] -> case (readMaybe n :: Maybe Int, readMaybe input) of
      (Just required, Just evaluations) -> print (admit required evaluations)
      _ -> die "Invalid evaluation record"
    [] -> checkGroup input
    _ -> die "Unknown core operation"

checkGroup :: String -> IO ()
checkGroup input =
  case readMaybe input of
    Nothing -> die "Invalid typed group at the interchange boundary"
    Just g -> do
      mapM_ (\(Finding level gate msg) -> putStrLn (intercalate "\t" [level,gate,msg])) (validate g)
      mapM_ (\(solver,item,prediction,result) -> putStrLn (intercalate "\t" ["probe",solver,item,show result,show prediction])) (probes g)
