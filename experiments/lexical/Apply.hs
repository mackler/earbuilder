import Transform
import Person
import System.Environment (getArgs)
import Text.Read (readMaybe)
import System.Exit (die)
main = do
 args <- getArgs
 case args of
  ["person",tag] -> case counterpart Speaker tag of
    Just (_,v) -> putStrLn v
    Nothing -> maybe (die "unsupported person") (putStrLn . snd) (counterpart Addressee tag)
  [dim,pole,s,n,w,v] | Just d <- readMaybe dim, Just a <- readMaybe pole, Just i <- readMaybe n ->
    let b = if a==First then Second else First in
    either die (\(m,q,x,y) -> mapM_ putStrLn [m,q,x,y]) (instantiate (Plan d a b) s i w v)
  _ -> die "bad arguments"
