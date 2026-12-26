module Core where

import Data.Char (isAlphaNum, isLetter, isMark, toLower)
import Data.List (group, isPrefixOf, nub, sort, tails)
import Mutation (replaceAt)

data Competence = Lexical | Joint | Grammar deriving (Read,Show,Eq)
data Placement = Statement | Question deriving (Read,Show,Eq)
data Modality = Audio | Picture | Complementary deriving (Read,Show,Eq)
data Target = Target String String String String String Competence String deriving (Read,Show)
data Source = Source String String String String deriving (Read,Show)
-- ID, the three utterances, accepted paraphrases, local picture ID,
-- optional (mention, canonical answer) pairs for order probes.
data Exercise = Exercise String String String String [String] String [(String,String)] deriving (Read,Show)
data Pair = Pair Exercise Exercise [(String,String)] deriving (Read,Show)
data Family = Family Source Placement String String String Modality [Pair] deriving (Read,Show)
data Control = Control Exercise String deriving (Read,Show)
data Group = Group Target String [String] [Family] [Control] deriving (Read,Show)
data Prediction = One String | Several [String] | NoPrediction | Uncertain deriving (Eq,Show)
data Outcome = Correct | Wrong | Abstained | Indeterminate deriving (Eq,Show)
data Finding = Finding String String String deriving Show
newtype Deck = Deck [String] deriving (Read, Show)
data Assessment = CorrectAnswer | IncorrectAnswer | UncertainAnswer | NotUnderstood | Unassessed deriving (Read,Show)

progress :: Deck -> [(String, Assessment)] -> ([String], [String])
progress (Deck clips) observations =
  let encountered = nub (map fst observations)
  in (sort encountered, sort [c | c <- clips, c `notElem` encountered])
norm :: String -> String
norm = map toLower . filter isAlphaNum
tokens :: String -> [String]
tokens = words . map (\c -> if isLetter c || isMark c then toLower c else ' ')
wordIn :: String -> String -> Bool
wordIn w s = map toLower w `elem` tokens s
offsets :: String -> String -> [Int]
offsets sub s = [i | (i,t) <- zip [0..] (tails s), sub `isPrefixOf` t]
strict :: String -> String -> String -> String -> Bool
strict a b original alternative = any (\i -> replaceAt a i original alternative == Right b) (offsets original a)
identifier :: Exercise -> String
identifier (Exercise i _ _ _ _ _ _) = i
accepted :: Exercise -> [String]
accepted (Exercise _ _ _ a alts _ _) = a:alts
anchor :: Placement -> Exercise -> String
anchor Statement (Exercise _ s _ _ _ _ _) = s
anchor Question (Exercise _ _ q _ _ _ _) = q
items :: Group -> [Exercise]
items (Group _ _ _ fs cs) = concat [ [a,b] | Family _ _ _ _ _ _ ps <- fs, Pair a b _ <- ps] ++ [e | Control e _ <- cs]

outcome :: [String] -> Prediction -> Outcome
outcome keys (One answer) | norm answer `elem` map norm keys = Correct
                          | otherwise = Wrong
outcome _ NoPrediction = Abstained
outcome keys (Several xs) | not (null xs) && all (\x -> outcome keys (One x)==Wrong) xs = Wrong
outcome _ _ = Indeterminate

validate :: Group -> [Finding]
validate g@(Group (Target lemma form sense pos features comp why) strategy inventory fs cs) =
  [err "target" "Missing target specification" | any null [lemma,form,sense,pos,features]] ++
  [err "competence" "S6 requires a justified grammatical objective" | (strategy=="S6") /= (comp==Grammar) || (comp==Grammar && null why)] ++
  [err "strategy" "Joint competence requires a joint strategy" | (strategy=="S8") /= (comp==Joint)] ++
  [err "structure" "Groups require contrast families and purposeful controls" | null fs || null cs] ++
  [err "identity" "Repeated exercise ID" | any ((>1).length) (group (sort (map identifier (items g))))] ++
  concatMap checkFamily fs ++ concatMap checkControl cs
 where
  err = Finding "error"
  warn = Finding "review"
  checkFamily (Family (Source edition loc original use) placement alt distinction deriv modality pairs) =
    [err "source" "Missing edition, locator, interpretation or usage record" | any null [edition,loc,original,use,distinction,deriv]] ++
    [err "source" "Published wording lacks exact target token" | not (any (\i -> either (const False) (const True) (replaceAt original i form alt)) (offsets form original))] ++
    [err "family" "No pairs" | null pairs] ++ concatMap (checkPair placement alt original modality) pairs ++
    [warn "F03" "Declared axes lack crossed combinations" | incomplete [axes | Pair _ _ axes <- pairs]]
  checkPair p alt original modality (Pair a b _) =
    [err "AC-07" (identifier b ++ " changes more than the selected occurrence or misses its exact form") | not (strict (anchor p a) (anchor p b) form alt)] ++
    [err "AC-08" (identifier b ++ " shares an accepted answer with the original") | any (\x -> outcome (accepted a) (One x)==Correct) (accepted b)] ++
    [warn "F12" (identifier a ++ " requires source-derivation review") | anchor p a /= original] ++
    concatMap (checkItem modality) [a,b]
  checkItem modality e@(Exercise _ s q a _ image _) =
    [err "AC-01" (identifier e ++ " has an empty utterance") | any null [s,q,a]] ++
    [err "modality" (identifier e ++ " has incompatible visual input") | (modality==Audio) /= null image] ++
    [warn "F01" (identifier e ++ " repeats a target spelling across utterances") | length (filter (wordIn form) [s,q,a])>1]
  checkControl (Control e@(Exercise _ s q a alts pic _) purpose) =
    checkItem (if null pic then Audio else Picture) e ++
    [err "AC-05" (identifier e ++ " includes a possible target form") | any (\w -> any (wordIn w) (s:q:a:alts)) (form:lemma:inventory)] ++
    [err "control" "Missing control purpose" | null purpose]
  incomplete [] = False
  incomplete rows = let axes=nub (concatMap (map fst) rows)
                        size axis=length (nub [v | row<-rows,(k,v)<-row,k==axis])
                    in any ((/=sort axes).sort.map fst) rows || length (nub (map sort rows)) < product (map size axes)

probes :: Group -> [(String,String,Prediction,Outcome)]
probes g@(Group (Target _ form _ _ _ _ _) _ _ families _) = [(name, identifier e, predict e, outcome (accepted e) (predict e)) | (name,predict)<-solvers,e<-items g]
 where
  order pick (Exercise _ s _ _ _ _ choices) = case sort [(i,a) | (mention,a)<-choices,i<-take 1 (offsets mention s)] of
    [] -> NoPrediction
    xs -> case pick xs of ((_,a):_) -> One a; [] -> NoPrediction
  -- A key-trained lookup is an optimistic finite-design audit, not a learner model.
  lookupGuess feature e = case feature e of
    "" -> NoPrediction
    x -> case nub [a | n<-items g, feature n==x, a<-take 1 (accepted n)] of
      [a] -> One a
      xs -> Several xs
  picture (Exercise _ _ _ _ _ image _) = image
  spoken (Exercise _ _ q _ _ _ _) = q
  sound (Exercise _ s q _ _ _ _) = case [w | w <- nub (form:[alt | Family _ _ alt _ _ _ _ <- families]), wordIn w (s++" "++q)] of
    [w] -> w
    _ -> ""
  memorized e = case [a | sound e /= "", n <- items g, sound n == sound e, a <- take 1 (accepted n)] of
    a:_ -> One a
    [] -> NoPrediction
  sharedRoot (Exercise _ s q _ _ _ _) =
    let stems x = [take 4 w | w <- tokens x, length w >= 5]
    in if any (\w -> w `elem` stems q) (stems s) then One "Áno." else NoPrediction
  solvers=[("first-learned-sound",memorized),("shared-prefix-yes",sharedRoot),("always-yes",const (One "Áno.")),("always-no",const (One "Nie.")),
           ("first-mention",order id),("last-mention",order reverse),
           ("fixed-image",lookupGuess picture),("fixed-question",lookupGuess spoken)]
