import Transform
import Control.Monad (unless)
main = do
 let run p = instantiate p "X tu." 0 "X" "Y"
 unless (run (Plan Kind First Second) == Right ("Y tu.","O čom je reč – o zvierati alebo o rastline?","O zvierati.","O rastline.")) (fail "category changes answer")
 unless (either (const True) (const False) (run (Plan Kind First First))) (fail "same-pole synonym")
 unless (either (const True) (const False) (instantiate (Plan Kind First Second) "XX" 1 "X" "Y")) (fail "substring")
