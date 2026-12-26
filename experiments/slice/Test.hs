import Mutation
import Control.Monad (unless, forM_)

main :: IO ()
main = do
  let check label result = unless result (fail label)
  check "preserve punctuation and select second occurrence"
    (replaceAt "pod, pod!" 5 "pod" "nad" == Right "pod, nad!")
  forM_ ["", "Žiaľ, ", "  ", "pod "] $ \prefix ->
    forM_ ["", "...", "  riekou."] $ \suffix ->
      check "unchanged surroundings" (replaceAt (prefix ++ "vezmem" ++ suffix)
        (length prefix) "vezmem" "vezmeš" == Right (prefix ++ "vezmeš" ++ suffix))
  check "inside word" (replaceAt "spod" 1 "pod" "nad" == Left WrongOccurrence)
  check "multiword" (replaceAt "pod" 0 "pod" "vedľa tej" == Left InvalidWord)
  check "same" (replaceAt "pod" 0 "pod" "pod" == Left Unchanged)
  check "wrong offset" (replaceAt "pod" (-1) "pod" "nad" == Left WrongOccurrence)
