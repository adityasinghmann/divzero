import java.io.*;
import java.util.*;

public class Main {
    static final String[] KEYS =
            {"", "", "abc", "def", "ghi", "jkl", "mno", "pqrs", "tuv", "wxyz"};

    static void extend(String digits, StringBuilder chosen, List<String> out) {
        //@ full
        if (chosen.length() == digits.length()) {
            out.add(chosen.toString());
            return;
        }
        //@ loop
        for (char letter : KEYS[digits.charAt(chosen.length()) - '0'].toCharArray()) {
            //@ choose
            chosen.append(letter);
            //@ deeper
            extend(digits, chosen, out);
            //@ undo
            chosen.setLength(chosen.length() - 1);
        //@ -
        }
    }

    static List<String> combinations(String digits) {
        //@ start
        List<String> out = new ArrayList<>();
        extend(digits, new StringBuilder(), out);
        return out;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        System.out.println(String.join("\n", combinations(in.readLine().trim())));
    //@ -
    }
}
