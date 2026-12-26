import Review
import Control.Monad (unless)
import qualified Data.Set as S

main :: IO ()
main = do
  let check label b = unless b (fail label)
  check "lemma leakage through another form" (placements (S.fromList ["vezmem","vezmeš"])
    ("Zajtra vezmeš spis.", "Kto príde?", "Ty.") == [Statement])
  check "no substring matches" (null (placements (S.singleton "pod") ("Spodok.","Kde?","Tam.")))
  check "paraphrase separates meaning from retrieval" (assessResponse "Odmietol ju." ["Neprijal ju."] "Neprijal ju!" == MeaningWithoutTarget)
  check "open answer review" (assessResponse "Odmietol ju." [] "Povedal nie." == NeedsReview)
