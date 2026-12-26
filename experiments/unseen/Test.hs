import Person
import Control.Monad (unless)
main = do
  unless (counterpart Speaker "VKesa+" == Just (Addressee,"VKesb+")) (fail "first to second")
  unless (counterpart Addressee "VKdsb-" == Just (Speaker,"VKdsa-")) (fail "second to first")
  unless (counterpart Speaker "VKesb+" == Nothing) (fail "inconsistent UD and XPOS")
