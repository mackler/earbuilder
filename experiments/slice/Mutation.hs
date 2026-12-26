module Mutation (MutationError(..), replaceAt) where

import Data.Char (isLetter, isMark)
import Data.List (stripPrefix)

data MutationError = InvalidWord | WrongOccurrence | Unchanged deriving (Eq, Show)

replaceAt :: String -> Int -> String -> String -> Either MutationError String
replaceAt sentence offset original alternative
  | not (word original && word alternative) = Left InvalidWord
  | offset < 0 || offset > length sentence || adjacent (reverse prefix) = Left WrongOccurrence
  | otherwise = case stripPrefix original rest of
      Just suffix | not (adjacent suffix) ->
        if original == alternative then Left Unchanged
        else Right (prefix ++ alternative ++ suffix)
      _ -> Left WrongOccurrence
  where
    (prefix, rest) = splitAt offset sentence
    word (c:cs) = isLetter c && all constituent cs
    word [] = False
    constituent c = isLetter c || isMark c
    adjacent (c:_) = constituent c
    adjacent [] = False
