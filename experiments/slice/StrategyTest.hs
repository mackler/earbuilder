import Domain
import Control.Monad (unless)
import Data.List (isPrefixOf)

main :: IO ()
main = do
  let anchor s = Occurrence "test" "1" 0 "Pod" "Eu7" "Case=Ins" s
      figurative = anchor "Pod vedením lekára."
      spatial = anchor "Pod sarkofágom zostalo palivo."
      pool = [figurative,figurative,spatial]
      check label b = unless b (fail label)
  check "source order and budget" (map original (select SourceFirst Pod pool) == replicate 2 (original figurative))
  check "contrast ranked and bounded" (map original (select ContrastFirst Pod pool) == map original [spatial,figurative])
  case templates Pod spatial of
    [vertical, badCase] -> do
      check "strict capitalized lexical contrast" (fst (evaluate spatial vertical) == Right "Nad sarkofágom zostalo palivo.")
      check "case gate" ("reject: case" `isPrefixOf` snd (evaluate spatial badCase))
      check "unchanged answer" (snd (evaluate spatial vertical{alternativeAnswer=Just (baseAnswer vertical)}) == "reject: invariant semantic answer")
    _ -> fail "expected two contrast hypotheses"
