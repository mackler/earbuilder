module Person where
data Person = Speaker | Addressee deriving (Eq,Show)
counterpart :: Person -> String -> Maybe (Person,String)
counterpart Speaker ['V','K',aspect,'s','a',pol] = Just (Addressee,['V','K',aspect,'s','b',pol])
counterpart Addressee ['V','K',aspect,'s','b',pol] = Just (Speaker,['V','K',aspect,'s','a',pol])
counterpart _ _ = Nothing
