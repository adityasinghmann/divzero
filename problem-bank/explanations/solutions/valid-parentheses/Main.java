import java.io.*;
import java.util.*;

public class Main {
    static boolean isValid(String s) {
        //@ start
        Map<Character, Character> partner = Map.of('(', ')', '[', ']', '{', '}');
        Deque<Character> waiting = new ArrayDeque<>();
        for (char c : s.toCharArray()) {
            //@ open
            if (partner.containsKey(c)) {
                waiting.push(partner.get(c));
            //@ close
            } else {
                if (waiting.isEmpty() || waiting.peek() != c) return false;
                waiting.pop();
            }
        //@ -
        }
        //@ done
        return waiting.isEmpty();
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        System.out.println(isValid(in.readLine().trim()));
    //@ -
    }
}
