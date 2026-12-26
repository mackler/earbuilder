module Main where
import Core
import Control.Monad (unless)
check label ok = unless ok (fail label)
main = do
  check "strict" (strict "Na čo sú dobré?" "Na čo sú prikrátke?" "dobré" "prikrátke")
  check "additional edits" (not (strict "Na čo sú dobré?" "Načo sú prikrátke?" "dobré" "prikrátke"))
  check "exact word" (not (strict "Podobne." "Nadobne." "Pod" "Nad"))
  check "wrong counterexample differs from abstention" (outcome ["Nie."] (One "Áno.") == Wrong && outcome ["Nie."] NoPrediction == Abstained)
  check "ambiguous guess" (outcome ["Nie."] (Several ["Nie.","Áno."]) == Indeterminate)
