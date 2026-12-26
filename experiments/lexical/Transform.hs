module Transform where
import Mutation (replaceAt)

data Dimension = Kind | Direction | Temporal | Possession deriving (Read,Show,Eq)
data Pole = First | Second deriving (Read,Show,Eq)
data Plan = Plan Dimension Pole Pole deriving (Read,Show)
instantiate :: Plan -> String -> Int -> String -> String -> Either String (String,String,String,String)
instantiate (Plan dim a b) s i word alt
  | a == b = Left "same semantic answer"
  | otherwise = do
      mutated <- either (Left . show) Right (replaceAt s i word alt)
      let (q,one,two) = frame dim
          answer First = one
          answer Second = two
      pure (mutated,q,answer a,answer b)
  where
    frame Kind = ("O čom je reč – o zvierati alebo o rastline?","O zvierati.","O rastline.")
    frame Direction = ("Ktorým smerom sa to deje?","Smerom nahor.","Smerom nadol.")
    frame Temporal = ("Kedy sa to deje vzhľadom na uvedenú udalosť?","Pred ňou.","Po nej.")
    frame Possession = ("Čo sa podľa vety deje s vlastníctvom predmetu?","Konajúca osoba ho získava.","Konajúca osoba sa ho vzdáva.")
