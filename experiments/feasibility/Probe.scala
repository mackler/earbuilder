import scala.io.Source
import scala.util.Using
@main def probe(path: String): Unit =
  val count = Using.resource(Source.fromFile(path, "UTF-8")) { source =>
    source.getLines().count(_.split("\t").slice(1, 4).toList == List("rúk", "ruka", "NOUN"))
  }
  require(count == 4)
  println(count)
