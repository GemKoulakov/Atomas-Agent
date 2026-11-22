package controller;

import ai.AI;
import ai.RandomAI;
import ai.AgentAPI;
import model.BasicState;
import model.State;
import view.GamePanel;

import javax.swing.*;
import java.awt.event.MouseAdapter;
import java.awt.event.MouseEvent;
import java.util.Scanner;
import java.util.Stack;

public class Main {
    public static void main(String[] args) {
        final boolean auto = true;

        final int[] clickIndices = new int[] {-2, -2};
        final BasicState game = new BasicState();
        final boolean[] paused = new boolean[] {false};

        final Stack<State> undoStack = new Stack<>();
        final Stack<State> redoStack = new Stack<>();

        String agentName = args.length > 0 ? args[0] : "RandomAI";
        boolean closeOnGameOver = args.length > 1 ? Boolean.parseBoolean(args[1]): false;
        boolean showVisuals = args.length > 2 ? Boolean.parseBoolean(args[2]): false;
        AI ai;

        if (agentName.equals("RandomAI")) {
            ai = new RandomAI();
        } else {
            ai = new AgentAPI(agentName);
}

        undoStack.push(game.copy());

        final GamePanel[] gpRef = new GamePanel[1];

        if (showVisuals) {
            JButton undo = new JButton("Undo");
            JButton redo = new JButton("Redo");
            JButton pause = new JButton("Play/Pause");

            gpRef[0] = new GamePanel(game, undo, redo, pause);

            undo.addMouseListener(new MouseAdapter() {
                @Override
                public void mouseClicked(MouseEvent e) {
                    if (!undoStack.isEmpty()) {
                        State previous = undoStack.pop();
                        redoStack.push(previous);
                        game.reset(previous);
                        gpRef[0].repaint();
                    }
                }
            });

            redo.addMouseListener(new MouseAdapter() {
                @Override
                public void mouseClicked(MouseEvent e) {
                    if (!redoStack.isEmpty()) {
                        State next = redoStack.pop();
                        undoStack.push(next);
                        game.reset(next);
                        gpRef[0].repaint();
                    }
                }
            });

            pause.addMouseListener(new MouseAdapter() {
                @Override
                public void mouseClicked(MouseEvent e) {
                    paused[0] = !paused[0];
                }
            });

            gpRef[0].addMouseListener(new MouseAdapter() {
                @Override
                public void mouseClicked(MouseEvent e) {
                    clickIndices[0] = gpRef[0].getSpaceIndex(e.getPoint());
                    clickIndices[1] = gpRef[0].getElementIndex(e.getPoint());
                }
            });

            SwingUtilities.invokeLater(() -> {
                JFrame frame = new JFrame("Puzzle");

                frame.setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);
                frame.setBounds(100, 100, 500, 600);
                frame.add(gpRef[0]);
                frame.setVisible(true);
                frame.setResizable(false);
            });
        }
        if (auto) {
            while (!game.gameOver()) {
                System.out.println(game);

                int move = ai.getMove(game);

                game.move(move);
                undoStack.push(game.copy());

                if (showVisuals) {
                    gpRef[0].makeMove(move);

                    try {
                        Thread.sleep(1000);
                    } catch (InterruptedException e) {
                        e.printStackTrace();
                    }
                }

                while (showVisuals && paused[0]) {
                    try {
                        Thread.sleep(10);
                    } catch (InterruptedException e) {
                        Thread.currentThread().interrupt();
                        return;
                    }
                }
            }
        } else {
            Scanner scanner = new Scanner(System.in);
            while (!game.gameOver()) {
//                System.out.println(game);
//                System.out.print("Move? ");
//                int move = scanner.nextInt();
                if (game.getCentreElement() == -3 || game.getCentreElement() == -1) {
                    while (clickIndices[1] < -1) {
                        try {
                            Thread.sleep(2);
                        } catch (InterruptedException e) {
                            e.printStackTrace();
                        }
                    }
                    game.move(clickIndices[1]);
                    undoStack.push(game.copy());
                    gpRef[0].makeMove(clickIndices[1]);
                } else {
                    while (clickIndices[0] < -1) {
                        try {
                            Thread.sleep(2);
                        } catch (InterruptedException e) {
                            e.printStackTrace();
                        }
                    }
                    game.move(clickIndices[0]);
                    undoStack.push(game.copy());
                    gpRef[0].makeMove(clickIndices[0]);
                }

                clickIndices[1] = -2;
                clickIndices[0] = -2;
                System.out.println(game);
//                gp.repaint();
//                gp.focusOn(game.getFocusElement());
            }
        }
        System.out.println("GAME OVER");
        System.out.println(game);
        System.out.println("EPISODE_SCORE=" + game.getScore());
        
        if(closeOnGameOver){
            System.exit(0);
        }
    }
}
