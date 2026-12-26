module Domain where
import Data.Char (toLower)
import Data.List (isInfixOf, sortOn)
import Data.Ord (Down(..))
import Mutation

data Lemma = Pod | Odmietnut | Vziat deriving (Eq, Show)
data Pos = Preposition | Verb deriving Show
data Sense = VerticalLocation | RejectClaim | TakePossession deriving Show
data Features = InstrumentalGovernment | MasculineSingularParticiple | FirstSingularPerfective deriving Show
data Target = Target Lemma Sense Pos Features String deriving Show
target :: Lemma -> Target
target Pod = Target Pod VerticalLocation Preposition InstrumentalGovernment "pod"
target Odmietnut = Target Odmietnut RejectClaim Verb MasculineSingularParticiple "odmietol"
target Vziat = Target Vziat TakePossession Verb FirstSingularPerfective "vezmem"

data Occurrence = Occurrence { locator :: String, token :: String, offset :: Int,
  surface :: String, sourceTag :: String, udFeatures :: String, original :: String } deriving Show
data Strategy = SourceFirst | ContrastFirst deriving Show
data Contrast = Contrast { replacement :: String, question :: String, baseAnswer :: String,
  alternativeAnswer :: Maybe String, conflict :: Maybe String } deriving Show

-- Closed templates for reviewed-by-author contexts. An unknown context cannot acquire an invented answer.
templates :: Lemma -> Occurrence -> [Contrast]
templates Pod o = case landmarks of
  Just (upper,lower) ->
    let q = "Čo je vyššie, " ++ upper ++ " alebo " ++ lower ++ "?"
    in [Contrast "nad" q (upper ++ ".") (Just (lower ++ ".")) Nothing,
        Contrast "na" q (upper ++ ".") Nothing (Just "case government requires repair")]
  Nothing -> [Contrast "nad" "Čo je vyššie?" "" Nothing (Just "no supported vertical object pair")]
  where
    landmarks | contains "železobetónovým obalom" o = Just ("obal","prach")
              | contains "sarkofágom" o = Just ("sarkofág","palivo")
              | otherwise = Nothing
templates Odmietnut _ =
  [Contrast "poprel" q "Nesúhlasil s nimi." (Just "Nesúhlasil s nimi.") Nothing,
   Contrast "preskúmal" q "Nesúhlasil s nimi." Nothing Nothing]
  where q = "Ako sa postavil k tvrdeniam o svojej vine?"
templates Vziat _ = []

contains :: String -> Occurrence -> Bool
contains needle = isInfixOf needle . map toLower . original

select :: Strategy -> Lemma -> [Occurrence] -> [Occurrence]
select SourceFirst _ = take 2
select ContrastFirst lemma = take 2 . sortOn (Down . relevant)
  where relevant o = case lemma of
          Pod -> any (`contains` o) ["obal","sarkofág"]
          Odmietnut -> contains "obvinenia" o
          Vziat -> contains "vezmem" o

evaluate :: Occurrence -> Contrast -> (Either MutationError String, String)
evaluate o c = (changed, verdict)
  where
    alternate = case surface o of
      "Pod" -> case replacement c of {"nad" -> "Nad"; "na" -> "Na"; s -> s}
      _ -> replacement c
    changed = replaceAt (original o) (offset o) (surface o) alternate
    verdict = case (changed, conflict c, alternativeAnswer c) of
      (Left _, _, _) -> "reject: strict mutation"
      (_, Just cause, _) -> "reject: " ++ cause
      (_, _, Nothing) -> "reject: unsupported answer"
      (_, _, Just a) | a == baseAnswer c -> "reject: invariant semantic answer"
      _ -> "candidate: independent review required"
