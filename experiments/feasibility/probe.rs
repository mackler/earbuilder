use std::{env, fs, io};
fn main() -> io::Result<()> {
    let text = fs::read_to_string(env::args().nth(1).expect("corpus path"))?;
    let count = text.lines().filter(|line| {
        let fields: Vec<_> = line.split('\t').collect();
        fields.get(1..4) == Some(&["rúk", "ruka", "NOUN"])
    }).count();
    assert_eq!(count, 4);
    println!("{count}");
    Ok(())
}
