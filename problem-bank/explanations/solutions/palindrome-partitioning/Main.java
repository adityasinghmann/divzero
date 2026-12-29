import java.io.*;
import java.util.*;

public class Main {
    static boolean isPalindrome(String piece) {
        //@ mirror
        return new StringBuilder(piece).reverse().toString().equals(piece);
    //@ -
    }

    static void extend(String s, int start, List<String> chosen, List<String> out) {
        //@ full
        if (start == s.length()) {
            out.add(String.join(" ", chosen));
            return;
        }
        //@ loop
        for (int end = start + 1; end <= s.length(); end++) {
            //@ check
            String piece = s.substring(start, end);
            if (!isPalindrome(piece)) continue;
            //@ choose
            chosen.add(piece);
            //@ deeper
            extend(s, end, chosen, out);
            //@ undo
            chosen.remove(chosen.size() - 1);
        //@ -
        }
    }

    static List<String> partitions(String s) {
        //@ start
        List<String> out = new ArrayList<>();
        extend(s, 0, new ArrayList<>(), out);
        return out;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        System.out.println(String.join("\n", partitions(in.readLine().trim())));
    //@ -
    }
}
